# -*- coding: utf-8 -*-
"""2026-12-10 10:40枠: Web組10分監視の検知（ブルロケ）を受けて、実ページを再取得して反映。

取得（2026-12-10 10:40〜10:42 JST・実HTML）:
  商品一覧 https://bluerocket-tcg.com/products?page=1..10（1〜9ページ176商品、10ページ目は0件）
            data-product-id / data-product-name / data-product-price / data-product-category で全176商品を取得
  掲載34 offer は /products/{id} の「買取価格（税込）」表示を1件ずつ個別取得して突合（34ページ）
            一覧の価格と商品ページの買取価格は34件すべて一致・差異なし
  掲載34件は一覧から欠落なし（売切れ・掲載終了なし）

結果: 値上がり1件（値下がりなし）
  30th CELEBRATION シュリンク有 18,300 -> 18,500
  残り33件は据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 10:40'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/10 10:40再取得・一覧9ページ176商品／商品ページの買取価格表示と個別照合）'

# (boxId, cond) -> (price, productId)  掲載34 offer 全件
bluerocket = {
    ('30th', 'sealed'): (18500, 1274),          # 18,300 -> 18,500
    ('30th', 'opened'): (16500, 1275),
    ('stormemerald', 'sealed'): (7000, 1209),
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (7000, 87),
    ('abysseye', 'opened'): (6300, 125),
    ('munikis', 'sealed'): (6900, 83),
    ('munikis', 'opened'): (6400, 123),
    ('megadream', 'sealed'): (10700, 82),
    ('megadream', 'opened'): (9500, 122),
    ('megabrave', 'sealed'): (7300, 80),
    ('megabrave', 'opened'): (6700, 120),
    ('megasymphonia', 'sealed'): (7100, 79),
    ('megasymphonia', 'opened'): (6300, 119),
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


def ranks(item, cond):
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price']))
    return out


old_rank = {}
for b in d['boxes']:
    for cond in ('sealed', 'opened'):
        for sid, v in ranks(b, cond).items():
            old_rank[(b['id'], cond, sid)] = v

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

new_rank = {}
for b in d['boxes']:
    for cond in ('sealed', 'opened'):
        for sid, v in ranks(b, cond).items():
            new_rank[(b['id'], cond, sid)] = v

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 10:40再取得で30th CELEBRATION有18,300→18,500へ値上げ（値下がりなし・他33件据え置き）。'
            'これで30th有は買取ひよこ19,000に次ぐ単独2位（シンソク18,300を抜く）。')

N = {
    'id': 'notice-1210-1040-bluerocket',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 30th CELEBRATION シュリンク有18,300→18,500でシンソクを抜いて単独2位（1位買取ひよこ19,000）',
    'body': ('10:39のWeb組10分監視でブルロケの変更を検知し、公式商品一覧（全9ページ・176商品）と'
             '掲載34件の商品ページ「買取価格（税込）」を全件取り直しました。値上がり1件・値下がりなしです。'
             '30th CELEBRATION シュリンク有 18,300→18,500円は、同額で並んでいたシンソク18,300円を抜いて単独2位になりました'
             '（1位は買取ひよこ19,000円、3位シンソク18,300円、4位買取EXPO大須18,200円・買取番長18,200円）。'
             'シュリンク無16,500円は据え置きで、順位も変わりません。'
             'ストームエメラルダ7,000/6,000・アビスアイ7,000/6,300・ムニキスゼロ6,900/6,400・メガドリームex 10,700/9,500・'
             'メガブレイブ7,300/6,700・メガシンフォニア7,100/6,300・ブラックボルト無17,000・ホワイトフレア無16,000・'
             'ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・テラスタルフェスex 14,600/14,000・'
             '超電ブレイカー23,000/22,200・楽園ドラゴーナ14,500/14,000・151無30,000・EB-04 12,500・EB-03 10,900・'
             'PRB-02 8,500・EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000・OP-01 28,200の33件は据え置きです。'
             '店頭買取は13:00〜19:00受付です。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if 'notices' in d and not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-10 10:40 JST（?page=1〜10の176商品を'
    'data-product-name / data-product-price / data-product-category で全件照合し、掲載34SKUは /products/{id} の'
    '「買取価格（税込）」表示とも1件ずつ一致を確認。30th CELEBRATION 18,500（18,300→18,500）。'
    '他33SKUは据え置き／https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
print('rank moves')
for b in d['boxes']:
    for cond in ('sealed', 'opened'):
        ob = old_rank.get((b['id'], cond, 'bluerocket'))
        nb = new_rank.get((b['id'], cond, 'bluerocket'))
        if ob != nb:
            print('  ', b['name'], cond, ob, '->', nb)
print('meta.notices', len(d['meta']['notices']))
