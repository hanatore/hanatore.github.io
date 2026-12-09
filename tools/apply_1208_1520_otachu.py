# -*- coding: utf-8 -*-
"""2026-12-08 15:20枠: おたちゅう。秋葉原5号店のポケカBOX買取表を再取得して反映。

取得（15:21 JST・curl 実HTML 295,107 bytes）:
  おたちゅう ポケカBOX https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/
    「2026年12月8日 買取情報」／本体表 142行（シュリンク有無別）
  おたちゅう ワンピBOX https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/
    「2026年12月5日 買取情報」／行12/02 のまま（追跡12SKUは12/07時点と同値）

<p class="screen-reader-text">に読み仮名が入る表組みなので、読み仮名とJANを除去した商品名で
1行ずつ突合した。追跡中のポケカBOX18種×シュリンク有無＝36件すべてを実ページと照合。
差分は 30th CELEBRATION（シュリンクあり）14,000 → 15,000円（行更新12/8）の1件のみ。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 15:20'
NOW = '2026-12-08T15:22:00+09:00'

# ---- おたちゅう ポケカBOX 実ページ（12/08表・142行から該当行を抜粋）box_id -> (sealed, opened) ----
otachu_pk = {
    'hadou': (5500, 4500),          # 行更新11/27
    '30th': (15000, 12000),         # シュリンク有は行更新12/8 ← 唯一の変更
    'stormemerald': (5500, 4500),
    'abysseye': (5500, 4000),
    'ninjaspinner': (5500, 4500),
    'munikis': (5000, 4500),
    'megadream': (9000, 6000),
    'infernox': (12000, 8500),
    'megabrave': (5500, 4000),
    'megasymphonia': (5500, 4000),
    'blackbolt': (15000, 10000),
    'whiteflare': (14000, 8000),
    'rocket': (16000, 9000),
    'heatwave': (13000, 7500),
    'terastal': (12000, 9000),
    'supervolt': (20000, 12000),
    'paradise': (11000, 5500),
    'f151': (30000, 25000),
}

U_OT = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
NOTE_OT_PK = ('おたちゅう。ポケカBOX買取表（12/08更新・全142行／12/08 15:21再取得・'
              'シュリンク有無36件を実HTMLと突合）')

changes = []
touched = set()

for b in d['boxes']:
    bid = b['id']
    if b.get('game') != 'pokeca':
        continue
    for o in b['offers']:
        if o.get('storeId') != 'otachu':
            continue
        if bid not in otachu_pk:
            raise SystemExit(f'unmapped otachu pk box: {bid}')
        new = otachu_pk[bid][0 if o.get('cond') == 'sealed' else 1]
        if o['price'] != new:
            changes.append((b['name'], o.get('cond'), o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['sourceUrl'] = U_OT
        o['note'] = NOTE_OT_PK
        touched.add(bid)

missing = set(otachu_pk) - touched
if missing:
    raise SystemExit(f'otachu pk boxes without offer: {sorted(missing)}')

# ---- 店舗メタ ----
for s in d['stores']:
    if s['id'] == 'otachu':
        s['lastChecked'] = TODAY
        s['note'] = ('宅配買取（秋葉原5号店）。ポケカBOX表は12/08更新で全142行（シュリンク有無別）、'
                     '12/08 15:21に全行再取得してシュリンク有無36件を実HTMLと突合、'
                     '30th CELEBRATION（シュリンクあり）が14,000→15,000円（行更新12/8）、他は据え置き。'
                     'ワンピBOX表は12/05更新（行12/02）のまま。')

# ---- お知らせ ----
OT_N = {
    'id': 'notice-1208-1520-otachu',
    'date': SLOT,
    'shop': 'おたちゅう。秋葉原5号店',
    'storeId': 'otachu',
    'game': 'pokeca',
    'title': 'おたちゅう 30th CELEBRATION（シュリンクあり）が14,000→15,000円に値上げ',
    'body': ('ポケカBOX買取表（12/08更新・全142行）を再取得し、追跡中の18種×シュリンク有無＝36件を'
             '1行ずつ照合しました。値上がり＝30th CELEBRATION シュリンクあり 14,000→15,000円'
             '（行更新12/8）。シュリンクなしは12,000円のままです。'
             'ハドウシーカー5,500/4,500・ストームエメラルダ5,500/4,500・アビスアイ5,500/4,000・'
             'ニンジャスピナー5,500/4,500・ムニキスゼロ5,000/4,500・メガドリームex9,000/6,000・'
             'インフェルノX12,000/8,500・メガブレイブ5,500/4,000・メガシンフォニア5,500/4,000・'
             'ブラックボルト15,000/10,000・ホワイトフレア14,000/8,000・ロケット団の栄光16,000/9,000・'
             '熱風のアリーナ13,000/7,500・テラスタルフェスex12,000/9,000・超電ブレイカー20,000/12,000・'
             '楽園ドラゴーナ11,000/5,500・151 30,000/25,000はいずれも据え置きです。'
             '買取金額は更新日時点の未開封・美品で、シュリンクなしはペリペリありの金額。'
             '4万円台のFUTURISTIC BOXや9,500円のエーフィ・ブラッキーも同日表にあります。'),
}
for key in ('notices',):
    d.setdefault(key, []).insert(0, OT_N)
d['meta']['notices'].insert(0, OT_N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'おたちゅう。秋葉原5号店 買取表 2026-12-08 15:21 JST（「2026年12月8日 買取情報」。'
    'ポケカBOX本体表142行をcurl実HTMLで取得し、読み仮名・JANを除いた商品名で追跡18種×シュリンク有無36件を'
    '1行ずつ突合。30th CELEBRATION シュリンク有14,000→15,000（行更新12/8）のみ変動、他35件は据え置き。'
    'ワンピBOX表は12/05更新・行12/02のままで12/07と同値／'
    'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/ ・'
    'https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
