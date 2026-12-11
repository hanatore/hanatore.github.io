# -*- coding: utf-8 -*-
"""2026-12-11 11:20枠: ブルロケ（Web組10分監視 11:19検知）を実ページで取り直して反映。

取得（2026-12-11 11:20〜11:23 JST）:
  https://bluerocket-tcg.com/products?page=1..10 を実HTML取得（9ページ177商品・10ページ目0件）
  data-product-id／data-product-name／data-product-price で一覧の買取金額（税込）を全件読み、
  掲載34SKUは /products/{id} の「買取価格（税込）」表示でも1件ずつ一致確認。

結果:
  値上がり4件 … メガドリームex無10,000→10,100 / メガブレイブ無7,000→7,200 /
               ロケット団の栄光無15,500→16,500 / テラスタルフェスex無14,000→14,100
  値下がり1件 … 熱風のアリーナ無15,200→15,000
  新規掲載4件 … 151 シュリンク有38,000 / ロケット団の栄光 有18,100 /
               ブラックボルト 有19,300 / ホワイトフレア 有18,000（いずれも /products/{id} で確認）
  他25SKUは据え置き。
"""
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

U_BR = 'https://bluerocket-tcg.com/products'
WORK = pathlib.Path('/workspace/work/web1211-1120')
listing = json.loads((WORK / 'br_listing.json').read_text(encoding='utf-8'))

# (boxId, cond) -> productId （ハナトレ掲載分33 offer ＋今回の新規4 offer）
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
NEW_IDS = {('f151', 'sealed'): 57, ('rocket', 'sealed'): 74,
           ('whiteflare', 'sealed'): 77, ('blackbolt', 'sealed'): 78}

store_names = {s['id']: s['short'] for s in d['stores']}
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/11 11:20再取得・一覧9ページ177商品／'
           '買取金額（税込）で全34SKU照合・個別ページの買取価格表示とも一致）')


def rankinfo(doc, bid, cond='sealed', sid='bluerocket'):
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


changed, seen = [], set()
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'bluerocket':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key not in BR_IDS:
            raise SystemExit(f'unmapped bluerocket offer: {key}')
        pid = BR_IDS[key]
        name, new = listing[str(pid)]
        seen.add(key)
        if o['price'] != new:
            changed.append((b['id'], b['name'], key[1], o['price'], new, pid))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_BR
        o['note'] = NOTE_BR
if set(BR_IDS) - seen:
    raise SystemExit('bluerocket keys not in data: ' + str(set(BR_IDS) - seen))

added = []
for (bid, cond), pid in NEW_IDS.items():
    box = next(b for b in d['boxes'] if b['id'] == bid)
    key = (bid, cond)
    if any(o['storeId'] == 'bluerocket' and (o.get('cond') or 'sealed') == cond
           for o in box['offers']):
        raise SystemExit(f'already exists: {key}')
    name, new = listing[str(pid)]
    box['offers'].append({
        'storeId': 'bluerocket', 'type': 'buy', 'cond': cond, 'price': new,
        'asOf': TODAY, 'source': 'actual', 'sourceUrl': U_BR, 'note': NOTE_BR,
    })
    added.append((bid, box['name'], cond, new, pid, name))


def rk(r):
    return f'{r["rank"]}位{"タイ" if r["tie"] else ""}'


print('=== ブルロケ 価格変動 ===')
reports = {}
for bid, nm, cond, was, now_p, pid in changed:
    r = rankinfo(before, bid, cond)
    n = rankinfo(d, bid, cond)
    reports[f'{bid}:{cond}'] = {'old': r, 'new': n, 'was': was, 'now': now_p, 'pid': pid}
    print(f'{nm} [{"有" if cond == "sealed" else "無"}] /{pid}: {was:,} -> {now_p:,} '
          f'({rk(r)} -> {rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
    print('   old board:', r['board'])
    print('   new board:', n['board'])
print('changed', len(changed))

print('=== ブルロケ 新規掲載 ===')
for bid, nm, cond, new, pid, pname in added:
    n = rankinfo(d, bid, cond)
    reports[f'new:{bid}:{cond}'] = {'new': n, 'price': new, 'pid': pid}
    print(f'{nm} [{"有" if cond == "sealed" else "無"}] /{pid} {pname}: {new:,} '
          f'({rk(n)}/{n["total"]}店, 1位 {n["best"]:,} {" / ".join(n["top"])})')
    print('   board:', n['board'])
print('added', len(added))

json.dump({'changed': changed, 'added': added, 'ranks': reports},
          open(WORK / 'report.json', 'w'), ensure_ascii=False, indent=1, default=str)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('prices written')
