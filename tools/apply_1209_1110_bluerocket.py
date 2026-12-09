# -*- coding: utf-8 -*-
"""2026-12-09 11:10枠: Blue Rocket（ブルロケ）秋葉原の実ページを再取得して反映。

取得（2026-12-09 11:10〜11:14 JST・curl 実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..9 （174商品）
  掲載34 offer は /products/{id} の「買取価格（税込）」表示を1件ずつ個別取得して突合（34ページ）。
  一覧の買取金額（税込）と商品ページの買取価格（税込）は34件すべて一致。

結果: 値上がり7件・値下がり1件（11:09の監視検知どおり）
  アビスアイ シュリンク無 6,000 -> 6,300
  ムニキスゼロ シュリンク有 6,600 -> 6,800 / 無 6,300 -> 6,400
  メガドリームex シュリンク無 9,000 -> 9,400
  メガブレイブ シュリンク無 5,900 -> 6,500
  メガシンフォニア シュリンク無 5,800 -> 6,000
  EB-03 Heroines Edition シュリンク有 10,800 -> 10,900
  OP-01 ロマンスドーン シュリンク有 28,500 -> 28,200
  残り26件は据え置き。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 11:10'
NOW = '2026-12-09T11:15:00+09:00'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/09 11:12再取得・一覧9ページ174商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)  掲載34 offer 全件
bluerocket = {
    ('30th', 'sealed'): (18000, 1274),
    ('30th', 'opened'): (16500, 1275),
    ('stormemerald', 'sealed'): (7000, 1209),
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (6600, 87),
    ('abysseye', 'opened'): (6300, 125),        # 6,000 -> 6,300
    ('munikis', 'sealed'): (6800, 83),          # 6,600 -> 6,800
    ('munikis', 'opened'): (6400, 123),         # 6,300 -> 6,400
    ('megadream', 'sealed'): (10400, 82),
    ('megadream', 'opened'): (9400, 122),       # 9,000 -> 9,400
    ('megabrave', 'sealed'): (7000, 80),
    ('megabrave', 'opened'): (6500, 120),       # 5,900 -> 6,500
    ('megasymphonia', 'sealed'): (6600, 79),
    ('megasymphonia', 'opened'): (6000, 119),   # 5,800 -> 6,000
    ('blackbolt', 'opened'): (17000, 118),
    ('whiteflare', 'opened'): (16000, 117),
    ('rocket', 'opened'): (15000, 114),
    ('heatwave', 'sealed'): (16000, 73),
    ('heatwave', 'opened'): (15200, 113),
    ('terastal', 'sealed'): (14600, 71),
    ('terastal', 'opened'): (14100, 111),
    ('supervolt', 'sealed'): (23500, 70),
    ('supervolt', 'opened'): (22500, 110),
    ('paradise', 'sealed'): (14500, 69),
    ('paradise', 'opened'): (14000, 109),
    ('f151', 'opened'): (30000, 97),
    ('eb04', 'sealed'): (12500, 236),
    ('eb03', 'sealed'): (10900, 229),           # 10,800 -> 10,900
    ('prb02', 'sealed'): (8500, 231),
    ('eb02', 'sealed'): (20000, 228),
    ('prb01', 'sealed'): (17500, 230),
    ('eb01', 'sealed'): (18500, 227),
    ('op05', 'sealed'): (38000, 217),
    ('op01', 'sealed'): (28200, 213),           # 28,500 -> 28,200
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
            ' 12/09 11:12再取得でアビスアイ無6,000→6,300、ムニキスゼロ有6,600→6,800・無6,300→6,400、'
            'メガドリームex無9,000→9,400、メガブレイブ無5,900→6,500、メガシンフォニア無5,800→6,000、'
            'EB-03有10,800→10,900へ値上げ、OP-01有28,500→28,200へ値下げ。'
            '30th 18,000/16,500・ストームエメラルダ7,000/6,000・アビスアイ有6,600・EB-04 12,500・EB-01 18,500ほか26件は据え置き。')

N = {
    'id': 'notice-1209-1110-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ アビスアイ無6,000→6,300で単独1位、メガドリームex無9,000→9,400・メガブレイブ無5,900→6,500・メガシンフォニア無5,800→6,000も1位へ、ムニキスゼロ有6,600→6,800・無6,300→6,400、EB-03有10,800→10,900、OP-01有28,500→28,200',
    'body': ('11:09の監視検知を受けて、公式商品一覧（全9ページ・174商品）と掲載34件の商品ページ'
             '「買取価格（税込）」を全件取り直しました。値上がり7件・値下がり1件です。'
             'アビスアイ シュリンク無 6,000→6,300円は買取EXPO大須・ラントゥ（6,200円）を抜いて単独1位、'
             'メガドリームex シュリンク無 9,000→9,400円は4店同額だった9,000円の並びを抜いて単独1位、'
             'メガブレイブ シュリンク無 5,900→6,500円も単独1位（2位は買取EXPO大須・ラントゥ6,000円）、'
             'メガシンフォニア シュリンク無 5,800→6,000円は買取ホムラ秋葉原と同額の1位タイから単独1位になりました。'
             'ムニキスゼロはシュリンク有 6,600→6,800円で買取EXPO大須と同額の4位タイ（1位はフルアヘッド8,000円）、'
             'シュリンク無 6,300→6,400円で1位は買取ホムラ名古屋6,600円のまま2位に上がっています。'
             'EB-03 Heroines Edition シュリンク有 10,800→10,900円は3位単独（1位はラントゥ・トレカバンク11,000円）。'
             '値下がりはOP-01 ロマンスドーン シュリンク有 28,500→28,200円で、8位から10位になりました'
             '（1位は買取ルデヤ31,300円）。30th CELEBRATION 18,000/16,500・ストームエメラルダ7,000/6,000・'
             'アビスアイ有6,600・メガドリームex有10,400・メガブレイブ有7,000・メガシンフォニア有6,600・'
             'ブラックボルト無17,000・ホワイトフレア無16,000・ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・'
             'テラスタルフェスex 14,600/14,100・超電ブレイカー23,500/22,500・楽園ドラゴーナ14,500/14,000・'
             '151無30,000・EB-04 12,500・PRB-02 8,500・EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000の26件は据え置きです。'
             '店頭買取は13:00〜19:00受付です。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if 'notices' in d and not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-09 11:12 JST（?page=1〜9の174商品を'
    'data-product-name / data-product-price / data-product-category で全件照合し、掲載34SKUは /products/{id} の'
    '「買取価格（税込）」表示とも1件ずつ一致を確認。アビスアイ6,600/6,300（無6,000→6,300）・'
    'ムニキスゼロ6,800/6,400（有6,600→6,800・無6,300→6,400）・メガドリームex 10,400/9,400（無9,000→9,400）・'
    'メガブレイブ7,000/6,500（無5,900→6,500）・メガシンフォニア6,600/6,000（無5,800→6,000）・'
    'EB-03 10,900（10,800→10,900）・OP-01 28,200（28,500→28,200）／'
    'https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
print('meta.notices', len(d['meta']['notices']))
