# -*- coding: utf-8 -*-
"""2026-12-09 16:40枠: Blue Rocket（ブルロケ）秋葉原の実ページを再取得して反映。

取得（2026-12-09 16:44〜16:50 JST・curl 実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..10 （9ページ176商品、10ページ目は0件）
  掲載34 offer は /products/{id} の「買取価格（税込）」表示を1件ずつ個別取得して突合（34ページ）。
  一覧の買取金額（税込）と商品ページの買取価格（税込）は34件すべて一致・差異なし。

結果: 値上がり8件（値下がりなし）
  30th CELEBRATION シュリンク有 18,000 -> 18,100
  アビスアイ シュリンク有 6,700 -> 6,800
  メガドリームex シュリンク有 10,600 -> 10,700 / 無 9,400 -> 9,500
  メガブレイブ シュリンク有 7,100 -> 7,200 / 無 6,500 -> 6,700
  メガシンフォニア シュリンク有 6,800 -> 7,000 / 無 6,000 -> 6,300
  残り26件は据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 16:40'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/09 16:40再取得・一覧9ページ176商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)  掲載34 offer 全件
bluerocket = {
    ('30th', 'sealed'): (18100, 1274),          # 18,000 -> 18,100
    ('30th', 'opened'): (16500, 1275),
    ('stormemerald', 'sealed'): (7000, 1209),
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (6800, 87),         # 6,700 -> 6,800
    ('abysseye', 'opened'): (6300, 125),
    ('munikis', 'sealed'): (6900, 83),
    ('munikis', 'opened'): (6400, 123),
    ('megadream', 'sealed'): (10700, 82),       # 10,600 -> 10,700
    ('megadream', 'opened'): (9500, 122),       # 9,400 -> 9,500
    ('megabrave', 'sealed'): (7200, 80),        # 7,100 -> 7,200
    ('megabrave', 'opened'): (6700, 120),       # 6,500 -> 6,700
    ('megasymphonia', 'sealed'): (7000, 79),    # 6,800 -> 7,000
    ('megasymphonia', 'opened'): (6300, 119),   # 6,000 -> 6,300
    ('blackbolt', 'opened'): (17000, 118),
    ('whiteflare', 'opened'): (16000, 117),
    ('rocket', 'opened'): (15000, 114),
    ('heatwave', 'sealed'): (16000, 73),
    ('heatwave', 'opened'): (15200, 113),
    ('terastal', 'sealed'): (14600, 71),
    ('terastal', 'opened'): (14000, 111),
    ('supervolt', 'sealed'): (23000, 70),
    ('supervolt', 'opened'): (22200, 110),
    ('paradise', 'sealed'): (14500, 69),
    ('paradise', 'opened'): (14000, 109),
    ('f151', 'opened'): (30000, 97),
    ('eb04', 'sealed'): (12500, 236),
    ('eb03', 'sealed'): (10900, 229),
    ('prb02', 'sealed'): (8500, 231),
    ('eb02', 'sealed'): (20000, 228),
    ('prb01', 'sealed'): (17500, 230),
    ('eb01', 'sealed'): (18500, 227),
    ('op05', 'sealed'): (38000, 217),
    ('op01', 'sealed'): (28200, 213),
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
            ' 12/09 16:40再取得で30th CELEBRATION有18,000→18,100、アビスアイ有6,700→6,800、'
            'メガドリームex有10,600→10,700・無9,400→9,500、メガブレイブ有7,100→7,200・無6,500→6,700、'
            'メガシンフォニア有6,800→7,000・無6,000→6,300へ値上げ（値下がりなし）。'
            'ストームエメラルダ7,000/6,000・アビスアイ無6,300・ムニキスゼロ6,900/6,400・ブラックボルト無17,000・'
            'ホワイトフレア無16,000・ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・'
            'テラスタルフェスex 14,600/14,000・超電ブレイカー23,000/22,200・楽園ドラゴーナ14,500/14,000・'
            '151無30,000・EB-04 12,500・EB-03 10,900・PRB-02 8,500・EB-02 20,000・PRB-01 17,500・'
            'EB-01 18,500・OP-05 38,000・OP-01 28,200ほか26件は据え置き。')

N = {
    'id': 'notice-1209-1640-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ メガシンフォニア有6,800→7,000でシンソクを抜いて単独1位、アビスアイ有6,700→6,800でシンソクと1位タイ、メガドリームex有10,600→10,700・メガブレイブ有7,100→7,200はシンソクと2位タイへ、30th有18,000→18,100で単独3位',
    'body': ('16:39の監視検知を受けて、公式商品一覧（全9ページ・176商品）と掲載34件の商品ページ'
             '「買取価格（税込）」を全件取り直しました。値上がり8件・値下がりなしです。'
             'メガシンフォニア シュリンク有 6,800→7,000円はシンソク6,900円を抜いて単独1位（前は買取ひよこ6,800円と同額の2位タイ）、'
             'シュリンク無 6,000→6,300円は2位ホムラ秋葉原5,800円に差を広げて1位のままです。'
             'アビスアイ シュリンク有 6,700→6,800円はシンソク6,800円と同額の1位タイ（前は2位）、'
             'シュリンク無6,300円は1位タイのまま据え置き。'
             'メガドリームex はシュリンク有 10,600→10,700円でトレカラウンジ別館10,600円を抜き、シンソク10,700円と同額の2位タイ（1位は買取ひよこ11,000円）、'
             'シュリンク無 9,400→9,500円は1位のまま（2位はラントゥ・ホムラ秋葉原・買取EXPO大須9,000円）。'
             'メガブレイブはシュリンク有 7,100→7,200円で2位タイに上がり（1位買取ひよこ7,400円・同額シンソク7,200円）、'
             'シュリンク無 6,500→6,700円は1位のまま（2位ラントゥ・買取EXPO大須6,000円）。'
             '30th CELEBRATION シュリンク有 18,000→18,100円はシンソク18,000円を抜いて単独3位になりました'
             '（1位買取ひよこ19,000円・2位買取番長18,200円）。'
             'ストームエメラルダ7,000/6,000・ムニキスゼロ6,900/6,400・アビスアイ無6,300・ブラックボルト無17,000・'
             'ホワイトフレア無16,000・ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・テラスタルフェスex 14,600/14,000・'
             '超電ブレイカー23,000/22,200・楽園ドラゴーナ14,500/14,000・151無30,000・EB-04 12,500・EB-03 10,900・'
             'PRB-02 8,500・EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000・OP-01 28,200と、'
             '30thシュリンク無16,500の26件は据え置きです。店頭買取は13:00〜19:00受付です。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if 'notices' in d and not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-09 16:44 JST（?page=1〜10の176商品を'
    'data-product-name / data-product-price / data-product-category で全件照合し、掲載34SKUは /products/{id} の'
    '「買取価格（税込）」表示とも1件ずつ一致を確認。30th CELEBRATION 18,100（18,000→18,100）・'
    'アビスアイ6,800/6,300（有6,700→6,800）・メガドリームex 10,700/9,500（有10,600→10,700・無9,400→9,500）・'
    'メガブレイブ7,200/6,700（有7,100→7,200・無6,500→6,700）・メガシンフォニア7,000/6,300（有6,800→7,000・無6,000→6,300）／'
    'https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
print('meta.notices', len(d['meta']['notices']))
