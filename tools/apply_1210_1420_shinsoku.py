# -*- coding: utf-8 -*-
"""2026-12-10 14:20枠: Web組10分監視（14:19検知）のシンソク変更を実ページで取り直して反映。

取得（2026-12-10 14:20〜14:25 JST・公式 /api/items の実データ）:
  ポケカBOX  type=BOX&brand=ポケモン 192種（全ページ）
  ワンピBOX  type=BOX&brand=ワンピース 25種
  HEROINES   query=HEROINES PRECIOUS（ONE PIECE HEROINES PRECIOUS BOX 12,000）
  PSA10      type=PSA&brand=ポケモン 790件から型番＋PSA10タグが一意に一致する19枚

結果:
  ポケカBOX 6件が値上がり（ハドウシーカー 6,500→6,600 / 30th CELEBRATION 18,300→18,500 /
  アビスアイ 7,100→7,200 / ムニキスゼロ 7,000→7,100 / インフェルノX 13,000→13,500 /
  メガブレイブ 7,400→7,500）。ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚は全件据え置き。
"""
import json
import pathlib
import datetime
import ast

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 14:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
API = json.loads(pathlib.Path('/workspace/work/shinsoku-1210-1420/api_all.json').read_text(encoding='utf-8'))

# 既存の対応表をそのまま使う（11:00枠のスクリプトから読み出し）
_tree = ast.parse((BASE / 'tools' / 'apply_1210_1100_shinsoku.py').read_text(encoding='utf-8'))
_maps = {}
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and getattr(_n.targets[0], 'id', '') in ('BOXMAP', 'PSAMAP'):
        _maps[_n.targets[0].id] = ast.literal_eval(_n.value)
BOXMAP = _maps['BOXMAP']
PSAMAP = _maps['PSAMAP']

box_items = {}
for it in API['ポケモン_BOX'] + API['ワンピース_BOX'] + API['HEROINES']:
    box_items.setdefault(it['name'], []).append(it)
psa_items = API['ポケモン_PSA']


def price_of(model_name):
    cands = box_items.get(model_name)
    if not cands:
        raise SystemExit('missing box: ' + model_name)
    prices = {c.get('postal_purchase_price_s') for c in cands}
    if len(prices) != 1:
        raise SystemExit(f'ambiguous box {model_name}: {prices}')
    p = prices.pop()
    if p is None:
        raise SystemExit('null price: ' + model_name)
    return int(p)


def psa_price_of(model, nm, rarity):
    cands = [i for i in psa_items if str(i.get('modelno')) == model and 'psa10' in [t['slug'] for t in i.get('tags', [])]]
    cands = [i for i in cands if i['name'] == nm and (rarity is None or (i.get('rarity') or '') == rarity)]
    if len(cands) != 1:
        raise SystemExit(f'psa match {model} {nm}: {len(cands)} -> {[c["name"] for c in cands]}')
    return int(cands[0]['postal_purchase_price_s'])


def ranked(card_offers):
    offs = [o for o in card_offers if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    return offs


store_names = {s['id']: s['short'] for s in d['stores']}


def rankinfo(offs):
    sk = next(o for o in offs if o['storeId'] == 'shinsoku')
    same = [o for o in offs if o['price'] == sk['price']]
    first = offs.index(same[0]) + 1
    best = offs[0]['price']
    return {
        'rank': first,
        'tie': len(same) > 1,
        'price': sk['price'],
        'total': len(offs),
        'best': best,
        'top': [store_names.get(o['storeId'], o['storeId']) for o in offs if o['price'] == best],
    }


old_rank, new_rank = {}, {}
for b in d['boxes']:
    offs = ranked(b['offers'])
    if not any(o['storeId'] == 'shinsoku' for o in offs):
        continue
    old_rank[b['id']] = rankinfo(offs)

changed = []
seen = set()
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if b['id'] not in BOXMAP:
            raise SystemExit('unmapped box: ' + b['id'])
        new = price_of(BOXMAP[b['id']])
        seen.add(b['id'])
        if o['price'] != new:
            changed.append((b['id'], b['name'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = 'シンソク 12/10 14:20 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）'
missing = set(BOXMAP) - seen
if missing:
    raise SystemExit('box ids in map not in data: ' + str(missing))

psa_changed = []
seen_p = set()
NOTE_PSA = 'シンソク 12/10 14:20 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if c['id'] not in PSAMAP:
            raise SystemExit('unmapped psa: ' + c['id'])
        model, nm, rar = PSAMAP[c['id']]
        new = psa_price_of(model, nm, rar)
        seen_p.add(c['id'])
        if o['price'] != new:
            psa_changed.append((c['name'], c.get('code'), model, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_PSA + f'（型番 {model}）'
missing_p = set(PSAMAP) - seen_p
if missing_p:
    raise SystemExit('psa ids in map not in data: ' + str(missing_p))

for b in d['boxes']:
    offs = ranked(b['offers'])
    if not any(o['storeId'] == 'shinsoku' for o in offs):
        continue
    new_rank[b['id']] = rankinfo(offs)


def rk(r):
    return f'{r["rank"]}位{"タイ" if r["tie"] else ""}'


print('=== changes ===')
for bid, nm, was, now_p in changed:
    r, n = old_rank[bid], new_rank[bid]
    print(f'{nm}: {was:,} -> {now_p:,} ({rk(r)} -> {rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
print('total', len(changed))
print('psa changes', psa_changed)

# ---- お知らせ本文 ----
def chg_line(bid):
    b = next(x for x in d['boxes'] if x['id'] == bid)
    r, n = old_rank[bid], new_rank[bid]
    return b['name'], r, n


parts = []
for bid, nm, was, now_p in changed:
    r, n = old_rank[bid], new_rank[bid]
    parts.append((nm, r['price'], now_p, rk(r), rk(n), n['best'], ' / '.join(n['top'])))

lines = []
for nm, was, now_p, r0, r1, best, top in parts:
    lines.append(f'{nm}が{was:,}→{now_p:,}円（{r0}→{r1}、1位{top}{best:,}円）')
chg_text = '。'.join(lines) + '。'

N = {
    'id': 'notice-1210-1420-shinsoku',
    'date': SLOT,
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': 'シンソク ポケカBOX6件値上がり 30th 18,500で2位タイ・アビスアイ7,200とメガブレイブ7,500は単独1位、ハドウシーカー6,600・ムニキスゼロ7,100・インフェルノX 13,500（ワンピBOX・PSA10は据え置き）',
    'body': (
        '14:19のWeb組10分監視でシンソクの変更を検知し、公式の郵送買取価格を実データで全件取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10は型番＋PSA10タグが一意に一致する19枚）。'
        '変動はポケカBOXの6件の値上がりです。'
        '30th CELEBRATIONが18,300→18,500円で4位→2位タイへ（サムライ18,500・ブルロケ秋葉原18,500と同額、1位買取ひよこ19,000円）。'
        'アビスアイが7,100→7,200円で1位タイから単独1位へ（2位ブルロケ秋葉原7,100円）。'
        'メガブレイブが7,400→7,500円で1位タイから単独1位へ（2位タイ買取ひよこ7,400・ブルロケ秋葉原7,400円）。'
        'ハドウシーカーが6,500→6,600円で9位タイ→5位タイ（同額5店、1位EXPO大須・買取ひよこ・買取番長6,800円）。'
        'ムニキスゼロが7,000→7,100円で2位タイ→単独2位（1位フルアヘッド8,000円）。'
        'インフェルノXが13,000→13,500円で6位タイ→5位タイ（ラントゥと同額、1位買取ひよこ15,700円）。'
        'その他のポケカBOX（ストームエメラルダ7,000・ニンジャスピナー6,500・メガシンフォニア7,200・'
        'MEGAドリームex 10,800・ブラックボルト19,300・ホワイトフレア18,000・151 39,000・超電ブレイカー23,000・'
        'テラスタルフェスex 14,600など）、ワンピBOX25種（EB-05 8,100・PRB-02 9,100・EB-03 10,600・OP-18 6,400・'
        'OP-17 7,500）、HEROINES PRECIOUS 12,000円、PSA10 19枚（リーリエ#397 9,000,000円・'
        'ロイヤルマスク#085 10,000,000円・マリオピカチュウ4,380,000円など）は全件据え置きです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}

for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-10 14:20 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はポケカBOX6件の値上がり＝ハドウシーカー6,600・30th CELEBRATION 18,500・アビスアイ7,200・'
    'ムニキスゼロ7,100・インフェルノX 13,500・メガブレイブ7,500、ワンピBOXとPSA10は全件据え置き／'
    'https://shinsoku-tcg.com/yuso-kaitori）',
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 14:20にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ポケカBOXが6件値上がり（30th 18,300→18,500で2位タイ、アビスアイ7,100→7,200とメガブレイブ7,400→7,500が単独1位、'
            'ハドウシーカー6,500→6,600、ムニキスゼロ7,000→7,100、インフェルノX 13,000→13,500）。'
            'ワンピBOX25種（EB-05 8,100・PRB-02 9,100・EB-03 10,600・OP-18 6,400）とHEROINES PRECIOUS 12,000、'
            'PSA10は全件据え置き。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
