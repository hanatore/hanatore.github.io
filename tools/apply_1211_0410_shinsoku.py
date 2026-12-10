# -*- coding: utf-8 -*-
"""2026-12-11 04:10枠: Web組10分監視（12/10 19:09 UTC＝12/11 04:09 JST検知）のシンソク変更を実ページで取り直して反映。

取得（2026-12-11 04:12〜04:20 JST）:
  /api/items … ポケカBOX 192種・ワンピBOX 25種・HEROINES PRECIOUS 1件・ポケカPSA 790件
  実ページ … https://shinsoku-tcg.com/yuso-kaitori （ポケカBOXカードの¥表示）
             https://shinsoku-tcg.com/yuso-kaitori/onepiece （ワンピBOXの¥表示）
             https://shinsoku-tcg.com/yuso-kaitori/items/<id> （PSA10は各商品ページの
             「郵送買取価格は、状態SでX円（2026年12月11日時点）」表記で15枚とも一致確認）

結果:
  ポケカBOX 3件（ハドウシーカー 6,600→6,500 / インフェルノX 13,500→13,600 /
  メガシンフォニア 7,200→7,300）
  ワンピBOX 2件（OP-18 神の支配 6,400→6,600 / OP-17 世界最強の戦士 7,500→7,700）
  PSA10 15枚が変動（リーリエ397 9,100,000 など）
"""
import json
import pathlib
import datetime
import ast

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-11'
U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
API = json.loads(pathlib.Path('/workspace/work/shinsoku-1210-1910/api_all.json').read_text(encoding='utf-8'))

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
    cands = [i for i in psa_items if str(i.get('modelno')) == model and 'psa10' in [t['slug'] for t in i.get('tags', [])]]
    cands = [i for i in cands if i['name'] == nm and (rarity is None or (i.get('rarity') or '') == rarity)]
    if len(cands) != 1:
        raise SystemExit(f'psa match {model} {nm}: {len(cands)} -> {[c["name"] for c in cands]}')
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
        'board': [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:8]],
    }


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
        o['note'] = ('シンソク 12/11 04:10 郵送買取価格一覧（状態S・減額なし／'
                     'ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）')
missing = set(BOXMAP) - seen
if missing:
    raise SystemExit('box ids in map not in data: ' + str(missing))

psa_changed = []
seen_p = set()
NOTE_PSA = 'シンソク 12/11 04:10 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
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

print('=== PSA changes ===')
for cid, nm, code, model, was, now_p in psa_changed:
    print(f'{nm} [{code}] {model}: {was:,} -> {now_p:,}')
print('psa changed', len(psa_changed))

json.dump({'box_changed': changed, 'psa_changed': psa_changed, 'ranks': rank_report},
          open('/workspace/work/shinsoku-1210-1910/report.json', 'w'), ensure_ascii=False, indent=1)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('prices written (notice/meta follow in a second step)')
