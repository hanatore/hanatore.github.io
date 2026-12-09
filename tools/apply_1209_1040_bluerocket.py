# -*- coding: utf-8 -*-
"""2026-12-09 10:40枠: Blue Rocket（ブルロケ）秋葉原の実ページを再取得して反映。

取得（2026-12-09 10:41〜10:44 JST・curl 実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..9 （167商品）
  data-product-name / data-product-price / data-product-category で全件照合し、
  ハナトレ掲載中のブルロケ34 offer は /products/{id} の「買取価格（税込）」表示とも
  1件ずつ突合（34商品ページを個別取得）。

結果: 値上がり3件（10:39の監視検知どおり）
  30th CELEBRATION シュリンク有 17,800 -> 18,000
  30th CELEBRATION シュリンク無 16,100 -> 16,500
  ストームエメラルダ シュリンク有 7,000 -> 7,100
  残り31件（ストームエメラルダ無6,000・アビスアイ6,500/6,000・ムニキスゼロ6,600/6,300・
  メガドリームex 10,300/9,000・メガブレイブ6,800/5,900・メガシンフォニア6,500/5,800・
  ブラックボルト無17,000・ホワイトフレア無16,000・ロケット団の栄光無15,000・
  熱風のアリーナ16,000/15,200・テラスタルフェスex 14,500/14,100・超電ブレイカー23,500/22,500・
  楽園ドラゴーナ14,500/14,000・151無30,000・EB-04 12,500・EB-03 10,800・PRB-02 8,500・
  EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000・OP-01 28,500）は据え置き。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 10:40'
NOW = '2026-12-09T10:44:00+09:00'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/09 10:42再取得・一覧9ページ167商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)  掲載34 offer 全件
bluerocket = {
    ('30th', 'sealed'): (18000, 1274),      # 17,800 -> 18,000
    ('30th', 'opened'): (16500, 1275),      # 16,100 -> 16,500
    ('stormemerald', 'sealed'): (7100, 1209),  # 7,000 -> 7,100
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (6500, 87),
    ('abysseye', 'opened'): (6000, 125),
    ('munikis', 'sealed'): (6600, 83),
    ('munikis', 'opened'): (6300, 123),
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
    ('eb04', 'sealed'): (12500, 236),
    ('eb03', 'sealed'): (10800, 229),
    ('prb02', 'sealed'): (8500, 231),
    ('eb02', 'sealed'): (20000, 228),
    ('prb01', 'sealed'): (17500, 230),
    ('eb01', 'sealed'): (18500, 227),
    ('op05', 'sealed'): (38000, 217),
    ('op01', 'sealed'): (28500, 213),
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
            ' 12/09 10:42再取得で30th CELEBRATIONがシュリンク有18,000・無16,500、'
            'ストームエメラルダがシュリンク有7,100へ値上げ（無6,000は据え置き）。'
            'アビスアイ6,500/6,000・ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500ほか31件は据え置き。')

N = {
    'id': 'notice-1209-1040-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 30th CELEBRATIONが有17,800→18,000・無16,100→16,500円、ストームエメラルダ有7,000→7,100円に値上げ',
    'body': ('10:39の監視検知を受けて、公式商品一覧（全9ページ・167商品）と掲載34件の商品ページ'
             '「買取価格（税込）」を全件取り直しました。値上がりは3件です'
             '（30th CELEBRATION シュリンク有 17,800→18,000円／シュリンク無 16,100→16,500円、'
             'ストームエメラルダ シュリンク有 7,000→7,100円）。'
             '30thシュリンク有は18,000円でシンソクと同額の2位タイ（1位は買取ひよこ18,200円）に上がり、'
             'シュリンク無は16,500円で買取番長（16,500円）と同額の1位タイに入りました'
             '（これまでの1位は買取番長、2位は買取ひよこ16,300円）。'
             'ストームエメラルダのシュリンク有は7,100円で2位のまま（1位は買取ひよこ7,200円）、'
             'シュリンク無6,000円も据え置きです。'
             'アビスアイ6,500/6,000・ムニキスゼロ6,600/6,300・EB-04 12,500・EB-01 18,500ほか31件は据え置きでした。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-09 10:42 JST（?page=1〜9の167商品を'
    'data-product-name / data-product-price / data-product-category で全件照合し、掲載34SKUは /products/{id} の'
    '「買取価格（税込）」表示とも1件ずつ一致を確認。30th CELEBRATION 18,000/16,500（有17,800→18,000・無16,100→16,500）、'
    'ストームエメラルダ7,100/6,000（有7,000→7,100）、アビスアイ6,500/6,000・ムニキスゼロ6,600/6,300・'
    'メガドリームex 10,300/9,000・メガブレイブ6,800/5,900・メガシンフォニア6,500/5,800・ブラックボルト無17,000・'
    'ホワイトフレア無16,000・ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・テラスタルフェスex 14,500/14,100・'
    '超電ブレイカー23,500/22,500・楽園ドラゴーナ14,500/14,000・151無30,000・EB-04 12,500・EB-03 10,800・'
    'PRB-02 8,500・EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000・OP-01 28,500／'
    'https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
print('notices', len(d['notices']), 'meta.notices', len(d['meta']['notices']))
