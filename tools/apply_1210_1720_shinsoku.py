# -*- coding: utf-8 -*-
"""2026-12-10 17:20枠: Web組10分監視（17:19検知）のシンソク変更を実ページで取り直して反映。

取得（2026-12-10 17:21〜17:23 JST・公式 /api/items の実データ＋実ページの¥表示で二重確認）:
  ポケカBOX  type=BOX&brand=ポケモン 192種（全ページ）
  ワンピBOX  type=BOX&brand=ワンピース 25種
  HEROINES   query=HEROINES PRECIOUS（ONE PIECE HEROINES PRECIOUS BOX 12,000）
  PSA10      type=PSA&brand=ポケモン 790件から型番＋PSA10タグが一意に一致する19枚

結果:
  ポケカBOX 4件が値上がり（ストームエメラルダ 7,000→7,100 / ニンジャスピナー 6,500→6,600 /
  メガブレイブ 7,500→7,600 / 熱風のアリーナ 16,000→16,200）。
  ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚は全件据え置き。
"""
import json
import pathlib
import datetime
import ast

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 17:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
API = json.loads(pathlib.Path('/workspace/work/shinsoku-1210-1720/api_all.json').read_text(encoding='utf-8'))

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
        'board': [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:8]],
    }


old_rank = {}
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
        o['note'] = 'シンソク 12/10 17:20 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）'
missing = set(BOXMAP) - seen
if missing:
    raise SystemExit('box ids in map not in data: ' + str(missing))

psa_changed = []
seen_p = set()
NOTE_PSA = 'シンソク 12/10 17:20 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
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

new_rank = {}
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
    print('   old board:', r['board'])
    print('   new board:', n['board'])
print('total', len(changed))
print('psa changes', psa_changed)

json.dump({'changed': changed, 'psa_changed': psa_changed,
           'old': {k: {kk: vv for kk, vv in v.items()} for k, v in old_rank.items()},
           'new': {k: {kk: vv for kk, vv in v.items()} for k, v in new_rank.items()}},
          open('/workspace/work/shinsoku-1210-1720/ranks.json', 'w'), ensure_ascii=False, indent=1)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('prices written (notice/meta follow in a second step)')
