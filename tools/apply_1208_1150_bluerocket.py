# -*- coding: utf-8 -*-
"""2026-12-08 11:50枠: Blue Rocket（ブルロケ）秋葉原の実ページを再取得して反映。

取得（11:50〜11:51 JST・curl 実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..9 （163商品・重複カード含む）
  各商品ページ /products/{id} の「買取価格（税込）」表示と data-product-price を10SKU個別照合。

ハナトレ掲載中のブルロケ対象10件（30th有/無・ストームエメラルダ有/無・アビスアイ有/無・
ムニキスゼロ有/無・EB-04・EB-01）を全件突合した結果:
  30th CELEBRATION シュリンク有 17,700 -> 17,800
  30th CELEBRATION シュリンク無 16,000 -> 16,100
  残り8件（ストームエメラルダ6,900/6,000・アビスアイ6,100/5,800・
  ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500）は据え置き。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 11:50'
NOW = '2026-12-08T11:52:00+09:00'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/08 11:51再取得・全9ページ163商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)
bluerocket = {
    ('30th', 'sealed'): (17800, 1274),          # 17,700 -> 17,800
    ('30th', 'opened'): (16100, 1275),          # 16,000 -> 16,100
    ('stormemerald', 'sealed'): (6900, 1209),   # 据え置き
    ('stormemerald', 'opened'): (6000, 1276),   # 据え置き
    ('abysseye', 'sealed'): (6100, 87),         # 据え置き
    ('abysseye', 'opened'): (5800, 125),        # 据え置き
    ('munikis', 'sealed'): (6600, 83),          # 据え置き
    ('munikis', 'opened'): (6300, 123),         # 据え置き
    ('eb04', 'sealed'): (12500, 236),           # 据え置き
    ('eb01', 'sealed'): (18500, 227),           # 据え置き
}

changes = []
touched = set()

for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'bluerocket':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key not in bluerocket:
            raise SystemExit(f'unmapped bluerocket offer: {key}')
        new, pid = bluerocket[key]
        if o['price'] != new:
            changes.append((f"{b['name']}（{'シュリンク有' if key[1] == 'sealed' else 'シュリンク無'}）",
                            o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = f'{U_BR}/{pid}'
        o['note'] = NOTE_BR + ('・シュリンク有' if key[1] == 'sealed' else '・シュリンク無し')
        touched.add(key)

missing = set(bluerocket) - touched
if missing:
    raise SystemExit(f'bluerocket offers without box: {sorted(missing)}')

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/08 11:51再取得で30th CELEBRATIONがシュリンク有17,800・無16,100へ値上げ、'
            'ストームエメラルダ6,900/6,000・アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300・'
            'EB-04 12,500・EB-01 18,500は据え置き。')

N = {
    'id': 'notice-1208-1150-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 30th CELEBRATIONが17,700→17,800・シュリ無16,000→16,100円に値上げ',
    'body': ('公式商品一覧（全9ページ・163商品）を再取得し、掲載中の10件を商品ページの「買取価格（税込）」まで'
             '個別に照合しました。値上げ＝30th CELEBRATION シュリンク有 17,700→17,800円、'
             'シュリンク無し 16,000→16,100円（+100円ずつ）。ストームエメラルダ6,900/6,000・'
             'アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300・EB-04 EGGHEAD CRISIS 12,500・'
             'EB-01 メモリアルコレクション18,500は据え置きです。30th CELEBRATION のシュリンク有は'
             'この時点で17,800円とハナトレ掲載店のなかで最高値です。店頭買取は13:00〜19:00受付、'
             '郵送は当日発送で価格保証。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-08 11:51 JST（?page=1〜9の163商品を'
    'data-product-name / data-product-price で全件照合し、掲載10SKUは /products/{id} の「買取価格（税込）」表示とも'
    '一致を確認。30th 17,800/16,100（有/無・+100）・ストームエメラルダ6,900/6,000・アビスアイ6,100/5,800・'
    'ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500／https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
