# -*- coding: utf-8 -*-
"""2026-12-11 11:10枠: Web組10分監視（11:09検知）のシンソク・ブルロケを実ページで取り直して反映。

取得（2026-12-11 11:10〜11:20 JST）:
  シンソク /api/items … ポケカBOX 192種・ワンピBOX 25種・HEROINES PRECIOUS 1件・ポケカPSA 790件
    実ページ /yuso-kaitori（ポケカBOXの¥表示）・/yuso-kaitori/onepiece（ワンピBOXの¥表示）で一致確認
    （BOXMAP 31件のうち30件はページの¥表示と一致、超電ブレイカーはページの表示枠外）
  ブルロケ https://bluerocket-tcg.com/products?page=1..10（9ページ176商品・10ページ目0件）
    掲載34 offer は一覧の買取金額（税込）で突合し、変動6件は /products/{id} の買取価格表示でも一致確認

結果:
  シンソク … OP-18 神の支配 6,500→6,600 / PRB-01 17,700→17,800 / EB-01 17,800→17,300
             PSA10 19枚・他28BOXは据え置き
  ブルロケ … ストームエメラルダ無6,000→6,300 / アビスアイ無6,300→6,500 / メガドリームex無9,800→10,000 /
             メガブレイブ有7,500→7,700・無6,900→7,000 / メガシンフォニア有7,200→7,300（他28SKU据え置き）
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
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_BR = 'https://bluerocket-tcg.com/products'

WORK = pathlib.Path('/workspace/work/web1211-1109')
API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))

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


# ブルロケ: 一覧から読んだ実値（(boxId, cond) -> (price, productId)）全34件
bluerocket = {}
_listing = {int(k): v for k, v in json.loads((WORK / 'br_listing.json').read_text(encoding='utf-8')).items()}
BR_IDS = {
    ('30th', 'sealed'): 1274, ('30th', 'opened'): 1275,
    ('stormemerald', 'sealed'): 1209, ('stormemerald', 'opened'): 1276,
    ('abysseye', 'sealed'): 87, ('abysseye', 'opened'): 125,
    ('munikis', 'sealed'): 83, ('munikis', 'opened'): 123,
    ('megadream', 'sealed'): 82, ('megadream', 'opened'): 122,
    ('megabrave', 'sealed'): 80, ('megabrave', 'opened'): 120,
    ('megasymphonia', 'sealed'): 79, ('megasymphonia', 'opened'): 119,
    ('blackbolt', 'opened'): 118, ('whiteflare', 'opened'): 117, ('rocket', 'opened'): 114,
    ('heatwave', 'sealed'): 73, ('heatwave', 'opened'): 113,
    ('terastal', 'sealed'): 71, ('terastal', 'opened'): 111,
    ('supervolt', 'sealed'): 70, ('supervolt', 'opened'): 110,
    ('paradise', 'sealed'): 69, ('paradise', 'opened'): 109,
    ('f151', 'opened'): 97,
    ('eb04', 'sealed'): 236, ('eb03', 'sealed'): 229, ('prb02', 'sealed'): 231,
    ('eb02', 'sealed'): 228, ('prb01', 'sealed'): 230, ('eb01', 'sealed'): 227,
    ('op05', 'sealed'): 217, ('op01', 'sealed'): 213,
}
for key, pid in BR_IDS.items():
    name, price = _listing[pid]
    bluerocket[key] = (price, pid)

store_names = {s['id']: s['short'] for s in d['stores']}


def rankinfo(doc, bid, cond='sealed', sid='shinsoku'):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    tgt = next((o for o in offs if o['storeId'] == sid), None)
    if tgt is None:
        return None
    same = [o for o in offs if o['price'] == tgt['price']]
    return {
        'rank': offs.index(same[0]) + 1,
        'tie': len(same) > 1,
        'price': tgt['price'],
        'total': len(offs),
        'best': offs[0]['price'],
        'top': [store_names.get(o['storeId'], o['storeId']) for o in offs if o['price'] == offs[0]['price']],
        'tie_names': [store_names.get(o['storeId'], o['storeId']) for o in same],
        'board': [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:9]],
    }


NOTE_SK = ('シンソク 12/11 11:10 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合・買取ページの¥表示と一致）')
NOTE_PSA = 'シンソク 12/11 11:10 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/11 11:12再取得・一覧9ページ176商品／買取金額（税込）で全34SKU照合）'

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

br_changed = []
br_seen = set()
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'bluerocket':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key not in bluerocket:
            raise SystemExit(f'unmapped bluerocket offer: {key}')
        new, pid = bluerocket[key]
        br_seen.add(key)
        if o['price'] != new:
            br_changed.append((b['id'], b['name'], o.get('cond') or 'sealed', o['price'], new, pid))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_BR
        o['note'] = NOTE_BR
if set(bluerocket) - br_seen:
    raise SystemExit('bluerocket keys not in data: ' + str(set(bluerocket) - br_seen))


def rk(r):
    return f'{r["rank"]}位{"タイ" if r["tie"] else ""}'


print('=== シンソク BOX changes ===')
rank_report = {}
for bid, nm, was, now_p in changed:
    r = rankinfo(before, bid, sid='shinsoku')
    n = rankinfo(d, bid, sid='shinsoku')
    rank_report['sk:' + bid] = {'old': r, 'new': n}
    print(f'{nm}: {was:,} -> {now_p:,} ({rk(r)} -> {rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
    print('   old board:', r['board'])
    print('   new board:', n['board'])
print('shinsoku box changed', len(changed))
print('shinsoku PSA changed', len(psa_changed))

print('=== ブルロケ changes ===')
for bid, nm, cond, was, now_p, pid in br_changed:
    r = rankinfo(before, bid, cond, sid='bluerocket')
    n = rankinfo(d, bid, cond, sid='bluerocket')
    rank_report[f'br:{bid}:{cond}'] = {'old': r, 'new': n}
    print(f'{nm} [{"有" if cond == "sealed" else "無"}] /{pid}: {was:,} -> {now_p:,} ({rk(r)} -> {rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
    print('   old board:', r['board'])
    print('   new board:', n['board'])
print('bluerocket changed', len(br_changed))

json.dump({'sk_box': changed, 'sk_psa': psa_changed, 'br': br_changed, 'ranks': rank_report},
          open(WORK / 'report.json', 'w'), ensure_ascii=False, indent=1)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('prices written')
