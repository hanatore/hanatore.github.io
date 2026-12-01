#!/usr/bin/env python3
"""ネクストジェン買取（川崎店・大阪日本橋店）の2026-12-01 未開封BOX買取表を data.json に反映する。

出典（原寸画像をダウンロードして目視照合＋公式サイト買取商品リストで二重確認）:
  https://x.com/ko7kory/status/2127614825589284875
  2026-12-01 13:04 JST「ポケモンカードゲーム買取価格更新【本日の買取価格】〔未開封BOX〕」
  画像: https://pbs.twimg.com/media/HYbOZ96a0AAg3Ir?format=jpg&name=orig （912x1129）
  公式: https://tcg-nextgen.com/index/index/product?cate=132 （ポケカ買取商品10件・同一価格）

同日の投稿（12:0x〜13:04 遊戯王・買取強化商品）も確認したが、登録済みBOX・カードに該当なし。
ワンピース（PRB-01・PRB-02）は12/01の更新投稿がないため11/29の値を据え置き。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

URL = 'https://x.com/ko7kory/status/2127614825589284875'
URL_SITE = 'https://tcg-nextgen.com/index/index/product?cate=132'
ASOF = '2026-12-01'
NOTE = '12/01 13:04 未開封BOX買取表（画像＋公式サイト買取商品リストで一致確認）'

# data.json のBOX id -> 12/01 未開封BOX買取価格（画像の目視値）
prices = {
    'hadou': 6100,          # ハドウシーカー
    '30th': 15000,          # 30th CELEBRATION
    'stormemerald': 5800,   # ストームエメラルダ
    'abysseye': 5800,       # アビスアイ
    'ninjaspinner': 6500,   # ニンジャスピナー
    'munikis': 6500,        # ムニキスゼロ
    'megadream': 9500,      # メガドリームex
    'infernox': 13000,      # インフェルノX
    'megabrave': 6000,      # メガブレイブ
    'megasymphonia': 5600,  # メガシンフォニア
}

boxes = {b['id']: b for b in d['boxes']}
changes = []
for bid, price in prices.items():
    b = boxes[bid]
    cur = next((o for o in b['offers'] if o['storeId'] == 'nextgen' and o.get('cond') == 'sealed'), None)
    old = cur.get('price') if cur else None
    if cur:
        if old != price:
            cur['price'] = price
            changes.append((bid, b['name'], old, price))
        cur['asOf'] = ASOF
        cur['source'] = 'actual'
        cur['sourceUrl'] = URL
        cur['note'] = NOTE
    else:
        b['offers'].append({
            'storeId': 'nextgen', 'type': 'buy', 'cond': 'sealed', 'price': price,
            'asOf': ASOF, 'source': 'actual', 'sourceUrl': URL, 'note': NOTE,
        })
        changes.append((bid, b['name'], None, price))

# 店舗情報・出典
store = next(s for s in d['stores'] if s['id'] == 'nextgen')
store['lastChecked'] = ASOF
store['note'] = (
    '価格の一次情報はX @ko7kory の毎日画像表（12/01 13:04投稿）と公式サイト買取商品リスト'
    '（https://tcg-nextgen.com/index/index/product?cate=132 ポケカ10件・同価格）。'
    '2026-12-01時点で公式の買取商品一覧はポケカ10件・ワンピ等は少数のみで、'
    'ワンピースBOX（PRB-01・PRB-02）は11/29が最新値。'
    '表記は「未開封BOX」価格で、シュリンク無の区分は掲載なし。'
    '郵送は事前予約→注文番号をLINE送信→受付確認後に発送。12BOX以上（または1カートン）・'
    'シングル合計10万円以上はヤマト着払い可。到着日検品後に当日中振込（遅くとも翌日）。'
    '価格保証は12:00〜18:30の予約＋当日発送＋翌日14〜16時着の3条件で、初回は住民票（3ヶ月以内）同梱が必要。'
    'PSA10の取扱は表になし（BOX・シングル・旧裏が中心）。'
)

srcs = d['meta']['sources']
old_line = next((s for s in srcs if s.startswith('ネクストジェン X @ko7kory')), None)
new_line = ('ネクストジェン X @ko7kory 12/01 13:04 ポケカ未開封BOX画像表（原寸DL→目視照合。'
            '公式サイト買取商品リスト cate=132 の10件と価格一致／'
            'https://x.com/ko7kory/status/2127614825589284875）。'
            'ワンピPRB-01¥20,000・PRB-02¥9,700は11/29投稿分を据え置き')
if old_line:
    srcs[srcs.index(old_line)] = new_line
else:
    srcs.append(new_line)

from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=9))).replace(microsecond=0).isoformat()
d['meta']['updatedAt'] = now
d['meta']['version'] = '0.8.2'

notice = {
    'date': ASOF, 'shop': 'ネクストジェン買取（川崎・大阪日本橋）', 'storeId': 'nextgen', 'game': 'pokeca',
    'title': '12/01更新：ハドウシーカー ¥6,800→¥6,100／30thは¥15,000で据え置き、メガシンフォニアは¥5,600へ',
    'body': ('12/01 13:04の未開封BOX買取表（画像＋公式サイト10件が同値）を反映。'
             'ハドウシーカー ¥6,800→¥6,100（-¥700）、インフェルノX ¥14,500→¥13,000（-¥1,500）、'
             'メガドリームex ¥10,200→¥9,500、ニンジャスピナー ¥7,200→¥6,500、ムニキスゼロ ¥7,000→¥6,500、'
             'アビスアイ ¥6,400→¥5,800、ストームエメラルダ ¥6,000→¥5,800、メガブレイブ ¥6,500→¥6,000、'
             'メガシンフォニア ¥6,200→¥5,600はいずれも値下げ。30th CELEBRATIONは¥15,000で据え置き（EXPOの¥15,500が上）。'
             'ワンピPRB-01・PRB-02は12/01の更新投稿がなく11/29のまま。川崎店は12:00〜19:00、大阪店は12:00〜20:00受付。'),
}
d['meta']['notices'] = [notice] + d['meta']['notices']

print('=== 変更点（ネクストジェン） ===')
for bid, name, old, new in changes:
    print(f'{bid:14} {name[:24]:26} {old} -> {new}')
print(f'変更 {len(changes)} 件')

with open(P, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('data.json を更新しました:', now)
