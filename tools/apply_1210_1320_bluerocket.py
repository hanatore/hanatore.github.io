# -*- coding: utf-8 -*-
"""2026-12-10 13:20枠: Web組10分監視（13:19検知）のブルロケ・シンソクを実ページで取り直して反映。

取得（2026-12-10 13:21〜13:24 JST・実HTML）:
  Blue Rocket 商品一覧 https://bluerocket-tcg.com/products?page=1..9（176商品・
    data-product-id/name/price/category を全件照合、掲載34SKUと突合）
  変動5件は /products/{id} の「買取価格（税込）」表示を個別に取得して一致を確認
  シンソク /api/items（ポケカBOX192・ワンピBOX25・HEROINES・PSA10 790件）→ 差分ゼロ

結果（ブルロケ）:
  メガドリームex シュリンク無 9,500 -> 9,800（単独1位のまま）
  メガブレイブ シュリンク無 6,800 -> 6,900（単独1位のまま）
  メガシンフォニア シュリンク無 6,300 -> 6,400（単独1位のまま）
  ロケット団の栄光 シュリンク無 15,000 -> 15,500（5位タイ -> 単独5位）
  超電ブレイカー シュリンク有 23,000 -> 22,500（11位タイ -> 13位タイ）
  他の29SKUは据え置き。ブラックボルトDX/ホワイトフレアDXは別商品なので混同しない。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 13:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/10 13:21再取得・一覧9ページ176商品を全件照合／変動分は商品ページの買取価格表示と個別照合）'

new_prices = {
    ('megadream', 'opened'): 9800,
    ('megabrave', 'opened'): 6900,
    ('megasymphonia', 'opened'): 6400,
    ('rocket', 'opened'): 15500,
    ('supervolt', 'sealed'): 22500,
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
print('total', len(changed))

N = {
    'id': 'notice-1210-1320-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 12/10 13:20：ロケット団の栄光 シュリンク無15,000→15,500、メガドリームex無9,500→9,800、メガブレイブ・メガシンフォニア無+100、超電ブレイカー有23,000→22,500（値上4・値下1）',
    'body': (
        '13:19のWeb組10分監視で検知したブルロケの変更を、13:21に公式商品一覧（全9ページ・176商品）で取り直し、'
        'ハナトレ掲載34SKUを全件照合しました。値上がり4件・値下がり1件です。'
        'ロケット団の栄光 シュリンク無が15,000→15,500円（ホムラ秋葉原と同額の6位タイ→単独5位、上はらいおん18,800・ホムラ名古屋17,000・EXPO大須/アムタフ大須16,500）。'
        'メガドリームex シュリンク無が9,500→9,800円で単独1位のまま（2位EXPO大須・ラントゥ9,000）。'
        'メガブレイブ シュリンク無が6,800→6,900円、メガシンフォニア シュリンク無が6,300→6,400円で、どちらも単独1位のままです。'
        '超電ブレイカー シュリンク有が23,000→22,500円へ値下げ（ラントゥ・シンソク23,000と同額の13位タイから13位へ、1位らいおん・ホムラ名古屋25,500）。'
        '変動5件は各商品ページの「買取価格（税込）」表示でも同額を確認しました。'
        '30th シュリンク有18,500・無17,000、EB-03 11,000、ブラックボルト無17,000（DX 20,500は別商品）、'
        'ホワイトフレア無16,000、アビスアイ7,100/6,300、ムニキスゼロ7,000/6,400ほか29SKUは据え置きです。'
        'シンソクは13:22に公式APIでポケカBOX192・ワンピBOX25・PSA10 19枚を再取得し、全件据え置き（差分ゼロ）でした。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}
for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-10 13:21 JST'
    '（?page=1〜9の176商品をdata-product-id/name/price/categoryで全件照合し、掲載34SKUの変動5件は'
    '/products/{id}の「買取価格（税込）」表示とも一致を確認。ロケット団の栄光 シュリンク無15,000→15,500、'
    'メガドリームex シュリンク無9,500→9,800、メガブレイブ シュリンク無6,800→6,900、'
    'メガシンフォニア シュリンク無6,300→6,400、超電ブレイカー シュリンク有23,000→22,500、他29件は据え置き／'
    'https://bluerocket-tcg.com/products）',
    'シンソク 公式 郵送買取価格一覧 2026-12-10 13:22 JST'
    '（/api/items でポケカBOX192件・ワンピBOX25件・HEROINES PRECIOUS・PSA10 790件から型番＋PSA10タグ一致19枚を再取得。'
    '掲載30BOX＋PSA10 19枚はすべて据え置き＝13:19検知分の差分ゼロ／https://shinsoku-tcg.com/yuso-kaitori）',
]

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 13:20再取得（一覧9ページ176商品・掲載34SKU）でロケット団の栄光 シュリンク無15,000→15,500（単独5位）、'
            'メガドリームex シュリンク無9,500→9,800（単独1位）、メガブレイブ シュリンク無6,800→6,900、'
            'メガシンフォニア シュリンク無6,300→6,400（各単独1位）、超電ブレイカー シュリンク有23,000→22,500へ値下げ。他29件は据え置き。')
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
