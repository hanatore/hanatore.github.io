# -*- coding: utf-8 -*-
"""2026-12-08 11:05枠: シンソク（郵送）とBlue Rocket（ブルロケ）の実ページを再取得して反映。

取得（11:02〜11:04 JST・curl 実HTML）:
  シンソク ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （BOX 192件・page6以降は0件）
  シンソク ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece （BOX 25件＋その他）
  超電ブレイカーはBOX一覧に出ないため ?q=超電 の検索で個別確認（23,600・据え置き）
  ブルロケ           https://bluerocket-tcg.com/products?page=1..9 （163商品）
HTML埋め込みJSONの postal_purchase_price_s（状態S）とページ表示の¥表記を照合済み。
ブルロケは data-product-price と「買取金額（税込）」表示が一致することを確認。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 11:05'
NOW = '2026-12-08T11:05:00+09:00'

shinsoku = {
    # 値上がり
    '30th': 17700,          # 17,500 -> 17,700
    'stormemerald': 6900,   # 6,800 -> 6,900
    'megabrave': 6500,      # 6,400 -> 6,500
    'op18': 6700,           # 6,600 -> 6,700
    'op17': 7600,           # 7,300 -> 7,600
    # 値下がり
    'eb03': 10500,          # 10,600 -> 10,500
    'prb01': 17800,         # 18,000 -> 17,800
    # 据え置き
    'hadou': 6700, 'abysseye': 6100, 'ninjaspinner': 6000, 'munikis': 6500,
    'megadream': 10500, 'infernox': 13000, 'megasymphonia': 6000,
    'blackbolt': 19500, 'whiteflare': 18000, 'rocket': 18500, 'heatwave': 16000,
    'terastal': 14300, 'supervolt': 23600, 'paradise': 14000, 'f151': 39000,
    'eb05': 7600, 'heroinesprecious': 12500, 'op16': 7100, 'eb04': 11000,
    'prb02': 8600, 'eb02': 20100, 'eb01': 17800, 'op05': 38100, 'op01': 28600,
}

# ブルロケ: (boxId, cond) -> (price, productId)
bluerocket = {
    ('30th', 'sealed'): (17700, 1274), ('30th', 'opened'): (16000, 1275),
    ('stormemerald', 'sealed'): (6900, 1209),   # 6,800 -> 6,900
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (6100, 87),         # 6,000 -> 6,100
    ('abysseye', 'opened'): (5800, 125),
    ('munikis', 'sealed'): (6600, 83),          # 6,500 -> 6,600
    ('munikis', 'opened'): (6300, 123),
    ('eb04', 'sealed'): (12500, 236),
    ('eb01', 'sealed'): (18500, 227),
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_SK_PK = 'シンソク 12/08 11:05 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_PK_SUPER = 'シンソク 12/08 11:05 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX一覧に未掲載のため ?q=超電 検索で個別照合）'
NOTE_SK_OP = 'シンソク 12/08 11:05 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/08 11:05 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／実ページ照合）'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/08 11:04・全9ページ163商品を実ページ照合）'

sk_changes, br_changes = [], []
sk_touched, br_touched = set(), set()

for b in d['boxes']:
    bid = b['id']
    for o in b['offers']:
        sid = o.get('storeId')
        if sid == 'shinsoku':
            if bid not in shinsoku:
                raise SystemExit(f'unmapped shinsoku box: {bid}')
            new = shinsoku[bid]
            if o['price'] != new:
                sk_changes.append((b['name'], o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['sourceUrl'] = U_SK
            if bid == 'supervolt':
                o['note'] = NOTE_SK_PK_SUPER
            elif bid == 'heroinesprecious':
                o['note'] = NOTE_SK_OP_OTHER
            else:
                o['note'] = NOTE_SK_PK if b['game'] == 'pokeca' else NOTE_SK_OP
            sk_touched.add(bid)
        elif sid == 'bluerocket':
            key = (bid, o.get('cond') or 'sealed')
            if key not in bluerocket:
                raise SystemExit(f'unmapped bluerocket offer: {key}')
            new, pid = bluerocket[key]
            if o['price'] != new:
                br_changes.append((f"{b['name']}（{'シュリンク有' if key[1] == 'sealed' else 'シュリンク無'}）",
                                   o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['sourceUrl'] = f'{U_BR}/{pid}'
            o['note'] = NOTE_BR + ('・シュリンク有' if key[1] == 'sealed' else '・シュリンク無し')
            br_touched.add(key)

if set(shinsoku) - sk_touched:
    raise SystemExit(f'shinsoku boxes without offer: {sorted(set(shinsoku) - sk_touched)}')
if set(bluerocket) - br_touched:
    raise SystemExit(f'bluerocket offers without box: {sorted(set(bluerocket) - br_touched)}')

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/08 11:05にポケカBOX192種・ワンピBOX25種を再取得し、30th 17,700・ストームエメラルダ6,900・'
            'メガブレイブ6,500・OP-17 7,600・OP-18 6,700へ値上げ、EB-03 10,500・PRB-01 17,800へ値下げ。'
            '超電ブレイカー23,600・ハドウシーカー6,700・151 39,000・HEROINES PRECIOUS 12,500は据え置き。')
    elif s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/08 11:04時点でストームエメラルダ6,900/6,000・アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300'
            '（シュリンク有/無）、30th 17,700/16,000・EB-04 12,500・EB-01 18,500は据え置き。')

N = {
    'id': 'notice-1208-1105-web',
    'date': SLOT,
    'shop': 'シンソク・ブルロケ',
    'storeId': '',
    'game': '',
    'title': 'シンソク 30th 17,700・ストーム6,900・メガブレイブ6,500／ブルロケもストーム6,900・アビス6,100・ムニキス6,600に',
    'body': ('シンソクはポケカBOX192種・ワンピBOX25種を全件再取得し、7件の値動きを反映しました。'
             '値上げ＝30th CELEBRATION 17,500→17,700円、ストームエメラルダ 6,800→6,900円、'
             'メガブレイブ 6,400→6,500円、OP-17 世界最強の戦士 7,300→7,600円、OP-18 神の支配 6,600→6,700円。'
             '値下げ＝EB-03 Heroines Edition 10,600→10,500円、PRB-01 THE BEST 18,000→17,800円。'
             'ハドウシーカー6,700・アビスアイ6,100・メガドリームex 10,500・151 39,000・超電ブレイカー23,600・'
             'HEROINES PRECIOUS 12,500・OP-05 38,100は据え置きです（状態S・減額なし）。'
             'ブルロケ秋葉原も全9ページ163商品を照合し、3件値上がり＝ストームエメラルダ 6,800→6,900円、'
             'アビスアイ 6,000→6,100円、ムニキスゼロ 6,500→6,600円（いずれもシュリンク有）。'
             '30th 17,700/16,000・EB-04 12,500・EB-01 18,500は据え置きです。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta']['disclaimer'] = d['meta']['disclaimer'].replace('2026-11-27〜12-07に', '2026-11-27〜12-08に')
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-08 11:05 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件・page6以降0件、'
    'ワンピBOX 25件を全件取得。埋め込みJSONの状態S価格とページ表示の¥表記を照合。30th 17,700・ストームエメラルダ6,900・'
    'メガブレイブ6,500・OP-17 7,600・OP-18 6,700・EB-03 10,500・PRB-01 17,800。超電ブレイカーはBOX一覧に未掲載のため'
    '?q=超電 で23,600を確認／https://shinsoku-tcg.com/yuso-kaitori）',
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-08 11:04 JST（?page=1〜9の163商品を'
    'data-product-name / data-product-price で全件照合し、「買取金額（税込）」表示と一致を確認。'
    'ストームエメラルダ6,900/6,000・アビスアイ6,100/5,800・ムニキスゼロ6,600/6,300（有/無）・30th 17,700/16,000・'
    'EB-04 12,500・EB-01 18,500／https://bluerocket-tcg.com/products）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('shinsoku changes', len(sk_changes))
for c in sk_changes:
    print('  ', c)
print('bluerocket changes', len(br_changes))
for c in br_changes:
    print('  ', c)
