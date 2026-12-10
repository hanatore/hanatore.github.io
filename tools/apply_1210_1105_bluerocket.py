# -*- coding: utf-8 -*-
"""2026-12-10 11:05枠: 同じ10:59検知のブルロケを実ページで再確認し、差分を反映。

取得（2026-12-10 11:04〜11:05 JST・実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..9（175商品・data-product-id/name/price/category）
  変動3件は /products/{id} の「買取価格（税込）」表示を個別に取得して一致を確認

結果: 値上がり3件
  30th CELEBRATION シュリンク無 16,500 -> 17,000（買取ひよこと1位タイへ）
  メガブレイブ シュリンク無 6,700 -> 6,800（単独1位のまま）
  EB-03 Heroines Edition 10,900 -> 11,000（ラントゥ・トレカバンクと1位タイへ）
  他の31件は据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 11:05'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/10 11:05再取得・一覧9ページ175商品を全件照合／変動分は商品ページの買取価格表示と個別照合）'

new_prices = {
    ('30th', 'opened'): 17000,
    ('megabrave', 'opened'): 6800,
    ('eb03', 'sealed'): 11000,
}

store_names = {s['id']: s['short'] for s in d['stores']}


def ranks(box, cond, override=None):
    offs = [o for o in box['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    lst = [(o['storeId'], override if override is not None and o['storeId'] == 'bluerocket' else o['price']) for o in offs]
    lst.sort(key=lambda x: -x[1])
    best = lst[0][1]
    r = [i for i, (s, p) in enumerate(lst) if s == 'bluerocket'][0] + 1
    return r, len(lst), best, [store_names.get(s, s) for s, p in lst if p == best]


old_rank = {}
for b in d['boxes']:
    for (bid, cond), _ in new_prices.items():
        if b['id'] == bid:
            old_rank[(bid, cond)] = ranks(b, cond)

changed = []
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'bluerocket':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key in new_prices and o['price'] != new_prices[key]:
            changed.append((b['id'], b['name'], key[1], o['price'], new_prices[key]))
            o['price'] = new_prices[key]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_BR
        o['note'] = NOTE_BR

print('=== changes ===')
for ch in changed:
    r = old_rank[(ch[0], ch[2])]
    n = ranks(next(b for b in d['boxes'] if b['id'] == ch[0]), ch[2])
    print(f'{ch[1]} ({ch[2]}): {ch[3]} -> {ch[4]} rank {r[0]}/{r[1]} -> {n[0]}/{n[1]} 1位 {n[2]} {" / ".join(n[3])}')

N = {
    'id': 'notice-1210-1105-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 30th CELEBRATION シュリンク無16,500→17,000で買取ひよこと1位タイ、EB-03 10,900→11,000で1位タイ、メガブレイブ無6,800（値上3件・値下なし）',
    'body': (
        '10:59のWeb組10分監視でブルロケの変更も検知していたため、11:05に公式商品一覧（全9ページ・175商品）を再取得し、'
        'ハナトレ掲載34SKUを全件照合しました。値上がり3件・値下がりなしです。'
        '30th CELEBRATION シュリンク無が16,500→17,000円で、買取ひよこ17,000円と同額の1位タイへ（4位→1位タイ）。'
        'EB-03 Heroines Editionが10,900→11,000円で、ラントゥ・トレカバンク11,000円と同額の1位タイへ（3位→1位タイ）。'
        'メガブレイブ シュリンク無が6,700→6,800円で単独1位のままです。'
        '変動3件は商品ページの「買取価格（税込）」表示でも同額を確認しました。'
        '30th シュリンク有18,500・アビスアイ7,000/6,300・ムニキスゼロ6,900/6,400・メガドリームex 10,700/9,500・'
        'メガブレイブ有7,400・メガシンフォニア7,100/6,300・ほか24件は据え置きです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}
for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-10 11:05 JST'
    '（?page=1〜9の175商品をdata-product-id/name/price/categoryで全件照合し、掲載34SKUの変動3件は'
    '/products/{id}の「買取価格（税込）」表示とも一致を確認。30th CELEBRATION シュリンク無16,500→17,000、'
    'EB-03 Heroines Edition 10,900→11,000、メガブレイブ シュリンク無6,700→6,800、他31件は据え置き／'
    'https://bluerocket-tcg.com/products）',
]

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 11:05再取得（一覧9ページ175商品・掲載34SKU）で30th CELEBRATION シュリンク無16,500→17,000'
            '（買取ひよこと1位タイ）、EB-03 10,900→11,000（ラントゥ・トレカバンクと1位タイ）、'
            'メガブレイブ無6,700→6,800（単独1位のまま）へ値上げ、他31件は据え置き。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
