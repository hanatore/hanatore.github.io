# -*- coding: utf-8 -*-
"""2026-12-08 19:50枠: Blue Rocket（ブルロケ）秋葉原の実ページを再取得して反映。

取得（19:51〜19:52 JST・curl 実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..9 （167商品）
  data-product-name / data-product-price / data-product-category で全件照合し、
  ハナトレ掲載分は /products/{id} の「買取価格（税込）」表示とも1件ずつ一致を確認。

(A) 既存のブルロケ10 offer を全件突合:
  ストームエメラルダ シュリンク有 6,900 -> 7,000（19:49の監視検知どおり）
  残り9件（30th 17,800/16,100・ストーム無6,000・アビスアイ6,100/5,800・
  ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500）は据え置き。

(B) ハナトレ収録BOXのうち、ブルロケの一覧に掲載があるが offer 未登録だったもの:
  ポケカ11BOX（メガドリームex・メガブレイブ・メガシンフォニア・ブラックボルト無・
  ホワイトフレア無・ロケット団の栄光無・熱風のアリーナ・テラスタルフェスex・
  超電ブレイカー・楽園ドラゴーナ・151無）とワンピ6BOX（EB-02・EB-03・PRB-01・
  PRB-02・OP-01・OP-05）に実価格を追加。いずれも既存店の1位は変わらない。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 19:52'
NOW = '2026-12-08T19:54:00+09:00'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/08 19:52再取得・一覧9ページ167商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)
existing = {
    ('30th', 'sealed'): (17800, 1274),
    ('30th', 'opened'): (16100, 1275),
    ('stormemerald', 'sealed'): (7000, 1209),   # 6,900 -> 7,000
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (6100, 87),
    ('abysseye', 'opened'): (5800, 125),
    ('munikis', 'sealed'): (6600, 83),
    ('munikis', 'opened'): (6300, 123),
    ('eb04', 'sealed'): (12500, 236),
    ('eb01', 'sealed'): (18500, 227),
}
added = {
    ('megadream', 'sealed'): (10300, 82),
    ('megadream', 'opened'): (9000, 122),
    ('megabrave', 'sealed'): (6800, 80),
    ('megabrave', 'opened'): (5900, 120),
    ('megasymphonia', 'sealed'): (6500, 79),
    ('megasymphonia', 'opened'): (5800, 119),
    ('blackbolt', 'opened'): (17000, 118),
    ('whiteflare', 'opened'): (16000, 117),
    ('rocket', 'opened'): (15000, 114),
    ('heatwave', 'sealed'): (16000, 73),
    ('heatwave', 'opened'): (15200, 113),
    ('terastal', 'sealed'): (14500, 71),
    ('terastal', 'opened'): (14100, 111),
    ('supervolt', 'sealed'): (23500, 70),
    ('supervolt', 'opened'): (22500, 110),
    ('paradise', 'sealed'): (14500, 69),
    ('paradise', 'opened'): (14000, 109),
    ('f151', 'opened'): (30000, 97),
    ('eb02', 'sealed'): (20000, 228),
    ('eb03', 'sealed'): (10800, 229),
    ('prb01', 'sealed'): (17500, 230),
    ('prb02', 'sealed'): (8500, 231),
    ('op01', 'sealed'): (28500, 213),
    ('op05', 'sealed'): (38000, 217),
}

changes = []
added_rows = []
touched = set()


def offer(price, cond, pid):
    return {
        'storeId': 'bluerocket',
        'type': 'buy',
        'cond': cond,
        'price': price,
        'asOf': TODAY,
        'source': 'actual',
        'sourceUrl': f'{U_BR}/{pid}',
        'note': NOTE_BR + ('・シュリンク有' if cond == 'sealed' else '・シュリンク無し'),
    }


boxes = {b['id']: b for b in d['boxes']}
for bid, cond in list(existing) + list(added):
    if bid not in boxes:
        raise SystemExit(f'missing box: {bid}')

# --- 既存10件 ---
for (bid, cond), (price, pid) in existing.items():
    b = boxes[bid]
    hit = None
    for o in b['offers']:
        if o.get('storeId') == 'bluerocket' and (o.get('cond') or 'sealed') == cond:
            hit = o
            break
    if hit is None:
        raise SystemExit(f'existing offer not found: {bid} {cond}')
    if hit['price'] != price:
        changes.append((f"{b['name']}（{'シュリンク有' if cond == 'sealed' else 'シュリンク無'}）", hit['price'], price))
    hit.update(offer(price, cond, pid))
    touched.add((bid, cond))

# --- 新規追加25件 ---
for (bid, cond), (price, pid) in added.items():
    b = boxes[bid]
    if any(o.get('storeId') == 'bluerocket' and (o.get('cond') or 'sealed') == cond for o in b['offers']):
        raise SystemExit(f'bluerocket offer already present: {bid} {cond}')
    b['offers'].append(offer(price, cond, pid))
    added_rows.append((b['name'], 'シュリンク有' if cond == 'sealed' else 'シュリンク無', price))

# --- 店舗レコード ---
for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = (
            '公式サイトの商品ページに買取価格（税込）を掲載。シュリンク有無別。'
            '12/08 19:52再取得で30th CELEBRATION 17,800/16,100・ストームエメラルダ7,000/6,000（有が19:49に6,900→7,000）・'
            'アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500。'
            '同日、掲載のみで未登録だったハナトレ収録BOX17種（メガドリームex・メガブレイブ・メガシンフォニア・'
            'ブラックボルト無・ホワイトフレア無・ロケット団の栄光無・熱風のアリーナ・テラスタルフェスex・超電ブレイカー・'
            '楽園ドラゴーナ・151無・EB-02・EB-03・PRB-01・PRB-02・OP-01・OP-05）も追加。'
            '店頭は予約承認当日の持込で価格保証、郵送は当日発送で価格保証。')

# --- 出典 ---
d['meta']['sources'][:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-08 19:52 JST（?page=1〜9の167商品を'
    'data-product-name / data-product-price / data-product-category で全件照合し、掲載分は /products/{id} の'
    '「買取価格（税込）」表示とも一致を確認。ストームエメラルダ7,000/6,000（有が6,900→7,000）・30th 17,800/16,100・'
    'アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500。追加＝メガドリームex 10,300/9,000・'
    'メガブレイブ6,800/5,900・メガシンフォニア6,500/5,800・ブラックボルト無17,000・ホワイトフレア無16,000・'
    'ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・テラスタルフェスex 14,500/14,100・超電ブレイカー23,500/22,500・'
    '楽園ドラゴーナ14,500/14,000・151無30,000・EB-02 20,000・EB-03 10,800・PRB-01 17,500・PRB-02 8,500・'
    'OP-01 28,500・OP-05 38,000／https://bluerocket-tcg.com/products）',
]

N = {
    'id': 'notice-1208-1952-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ ストームエメラルダ（シュリンク有）が6,900→7,000円に値上げ',
    'body': ('公式商品一覧（全9ページ・167商品）を再取得し、掲載分を商品ページの「買取価格（税込）」まで個別に照合しました。'
             '値上げ＝ストームエメラルダ シュリンク有 6,900→7,000円（シンソクと同額の2位タイ）。'
             '30th CELEBRATION 17,800/16,100・アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300・'
             'EB-04 EGGHEAD CRISIS 12,500・EB-01 メモリアルコレクション18,500は据え置きです。'
             'あわせて一覧に掲載されていたハナトレ収録BOX17種（メガドリームex・メガブレイブ・メガシンフォニア・'
             'ブラックボルト・ホワイトフレア・ロケット団の栄光・熱風のアリーナ・テラスタルフェスex・超電ブレイカー・'
             '楽園ドラゴーナ・151・EB-02・EB-03・PRB-01・PRB-02・OP-01・OP-05）の買取価格も追加しました。'
             '店頭買取は13:00〜19:00受付、郵送は当日発送で価格保証。'),
}
if not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)
if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
print('added', len(added_rows))
for a in added_rows:
    print('  +', a)
