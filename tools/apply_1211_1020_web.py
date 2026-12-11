# -*- coding: utf-8 -*-
"""2026-12-11 10:20枠: Web組10分監視（10:19検知）のシンソク・海峡通信を実ページで取り直して反映。

取得（2026-12-11 10:20〜10:23 JST）:
  シンソク /api/items … ポケカBOX 192種・ワンピBOX 25種・HEROINES PRECIOUS 1件・ポケカPSA 790件
    実ページ /yuso-kaitori（ポケカBOXの¥表示）・/yuso-kaitori/onepiece（ワンピBOXの¥表示）で一致確認
  海峡通信 https://www.mobile-ichiban.com/Prod/3/04
    更新日:2026年12月11日・全31商品（page1 20件はcurl、page2 11件はブラウザでページャー2）

結果:
  シンソク … OP-18 神の支配 6,600 -> 6,500（5位タイ -> 7位タイ）。他30BOX・PSA10 19枚は据え置き
  海峡通信 … 掲載5BOXと店舗note記載は据え置き。30th カードセット9種セット 12,300円が新規掲載
"""
import ast
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-11'
SLOT = '12/11 10:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_KK = 'https://www.mobile-ichiban.com/Prod/3/04'
API = json.loads(pathlib.Path('/workspace/work/shinsoku-1211-1019/api_all.json').read_text(encoding='utf-8'))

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
    for c in cands:
        if not c.get('is_postal_buy_target'):
            raise SystemExit('not postal target: ' + model_name)
    return int(p)


def psa_price_of(model, nm, rarity):
    cands = [i for i in psa_items if str(i.get('modelno')) == model
             and 'psa10' in [t['slug'] for t in i.get('tags', [])]
             and i['name'] == nm and (rarity is None or (i.get('rarity') or '') == rarity)]
    if len(cands) != 1:
        raise SystemExit(f'psa match {model} {nm}: {len(cands)}')
    it = cands[0]
    if it.get('postal_purchase_price_s') is None:
        raise SystemExit('null psa price: ' + nm)
    return int(it['postal_purchase_price_s'])


store_names = {s['id']: s['short'] for s in d['stores']}


def rankinfo(doc, bid, cond='sealed'):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    sk = next((o for o in offs if o['storeId'] == 'shinsoku'), None)
    if sk is None:
        return None
    same = [o for o in offs if o['price'] == sk['price']]
    return {
        'rank': offs.index(same[0]) + 1,
        'tie': len(same) > 1,
        'price': sk['price'],
        'total': len(offs),
        'best': offs[0]['price'],
        'top': [store_names.get(o['storeId'], o['storeId']) for o in offs if o['price'] == offs[0]['price']],
        'tie_names': [store_names.get(o['storeId'], o['storeId']) for o in same],
        'board': [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:9]],
    }


NOTE_SK = ('シンソク 12/11 10:20 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）')
NOTE_KK = ('モバイル一番（海峡通信）公式サイト ポケモン トレーディングカード買取表'
           '（更新日:2026年12月11日・新品/シュリンク付き未開封・12/11 10:22に全31商品2ページ再確認）')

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
        o['note'] = NOTE_SK
missing = set(BOXMAP) - seen
if missing:
    raise SystemExit('box ids in map not in data: ' + str(missing))

psa_changed = []
seen_p = set()
NOTE_PSA = 'シンソク 12/11 10:20 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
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
            psa_changed.append((c['id'], c['name'], c.get('code'), model, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_PSA + f'（型番 {model}）'
missing_p = set(PSAMAP) - seen_p
if missing_p:
    raise SystemExit('psa ids in map not in data: ' + str(missing_p))

# 海峡通信: 実ページで確認した値（据え置き）
KK = {'hadou': 6400, '30th': 15000, 'stormemerald': 6000, 'megadream': 9500, 'f151': 40500}
kk_bad = []
kk_seen = set()
for b in d['boxes']:
    if b['id'] not in KK:
        continue
    for o in b['offers']:
        if o.get('storeId') != 'kaikyo':
            continue
        kk_seen.add(b['id'])
        if o['price'] != KK[b['id']]:
            kk_bad.append((b['id'], o['price'], KK[b['id']]))
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_KK
        o['note'] = NOTE_KK
if kk_bad:
    raise SystemExit('kaikyo mismatch: ' + str(kk_bad))
if set(KK) - kk_seen:
    raise SystemExit('kaikyo 未反映: ' + str(set(KK) - kk_seen))


def rk(r):
    return f'{r["rank"]}位{"タイ" if r["tie"] else ""}'


print('=== BOX changes ===')
rank_report = {}
for bid, nm, was, now_p in changed:
    r = rankinfo(before, bid)
    n = rankinfo(d, bid)
    rank_report[bid] = {'old': r, 'new': n}
    print(f'{nm}: {was:,} -> {now_p:,} ({rk(r)} -> {rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
    print('   old board:', r['board'])
    print('   new board:', n['board'])
print('box changed', len(changed))
print('kaikyo 5BOX unchanged OK')

print('=== PSA changes ===')
for cid, nm, code, model, was, now_p in psa_changed:
    print(f'{nm} [{code}] {model}: {was:,} -> {now_p:,}')
print('psa changed', len(psa_changed))

json.dump({'box_changed': changed, 'psa_changed': psa_changed, 'ranks': rank_report},
          open('/workspace/work/shinsoku-1211-1019/report.json', 'w'), ensure_ascii=False, indent=1)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('prices written')
