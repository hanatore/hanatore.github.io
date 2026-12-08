# -*- coding: utf-8 -*-
"""2026-12-08 16:00枠: シンソク（郵送）の実ページを再取得して反映。

取得（16:00 JST・curl 実HTML）:
  シンソク ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （192件で5ページ完結、page=6は空）
  シンソク ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （25件・1ページ）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で12,500円を再確認

埋め込みJSONの postal_purchase_price_s（状態S）を各カードの表示¥価格と1件ずつ照合し、
追跡31BOX（ポケカ18・ワンピ13）の全てで実ページ一致を確認した。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 16:00'
NOW = '2026-12-08T16:01:00+09:00'

shinsoku = {
    'hadou': 6800, '30th': 18000, 'stormemerald': 7000, 'abysseye': 6500,
    'ninjaspinner': 6500, 'munikis': 6700, 'megadream': 10500, 'infernox': 13000,
    'megabrave': 6800, 'megasymphonia': 6500, 'blackbolt': 19500, 'whiteflare': 18000,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14500, 'supervolt': 23000,
    'paradise': 14000, 'f151': 39000,
    'op18': 6700, 'eb05': 7600, 'heroinesprecious': 12500, 'op17': 7500,
    'op16': 7100, 'eb04': 11000, 'eb03': 10500, 'prb02': 8600, 'eb02': 20100,
    'prb01': 17800, 'eb01': 17800, 'op05': 38100, 'op01': 28600,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK_PK = 'シンソク 12/08 16:00 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/08 16:00 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/08 16:00 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'

changes = []
touched = set()
for b in d['boxes']:
    bid = b['id']
    for o in b['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if bid not in shinsoku:
            raise SystemExit(f'unmapped shinsoku box: {bid}')
        new = shinsoku[bid]
        if o['price'] != new:
            changes.append((b['name'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['sourceUrl'] = U_SK
        o['note'] = (NOTE_SK_OP_OTHER if bid == 'heroinesprecious'
                     else NOTE_SK_PK if b['game'] == 'pokeca' else NOTE_SK_OP)
        touched.add(bid)

if set(shinsoku) - touched:
    raise SystemExit(f'boxes without offer: {sorted(set(shinsoku) - touched)}')

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/08 16:00にポケカBOX192種・ワンピBOX25種を再取得し、ハドウシーカー6,800・'
            'アビスアイ6,500・ニンジャスピナー6,500・メガブレイブ6,800・メガシンフォニア6,500へ値上げ、'
            '超電ブレイカー23,600→23,000・OP-17 7,600→7,500へ値下げ。'
            '30th CELEBRATION 18,000・テラスタルフェスex 14,500・151 39,000・ワンピ他は据え置き。')

N = {
    'id': 'notice-1208-1600-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 16:00：ハドウシーカー6,800・メガブレイブ6,800で単独トップ、超電ブレイカーは23,600→23,000',
    'body': ('ポケカBOX192種・ワンピBOX25種を全件再取得し、7件の値動きを反映しました。'
             '値上げ＝ハドウシーカー 6,700→6,800円、アビスアイ 6,200→6,500円、'
             'ニンジャスピナー 6,000→6,500円、メガブレイブ 6,600→6,800円、'
             'メガシンフォニア 6,300→6,500円。値下げ＝超電ブレイカー 23,600→23,000円、'
             'OP-17 世界最強の戦士 7,600→7,500円。'
             '新1位はハドウシーカー6,800円（ひよこ・ホムラ6,700を抜いて単独トップ）と、'
             'メガブレイブ6,800円（EXPO・ラントゥ6,700を抜いて単独トップ）。'
             'メガシンフォニア6,500円は買取EXPOと同額のトップタイ、'
             'アビスアイ6,500円はEXPO 6,600円に次ぐ3位タイ、'
             'ニンジャスピナー6,500円はらいおん7,200・フルアヘッド7,000に次ぐ3位タイ。'
             '30th CELEBRATION 18,000・ストームエメラルダ7,000・ムニキスゼロ6,700・'
             'MEGAドリームex 10,500・インフェルノX 13,000・ブラックボルト19,500・ホワイトフレア18,000・'
             'ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,500・'
             '楽園ドラゴーナ14,000・151 39,000、'
             'ワンピはOP-18 6,700・EB-05 7,600・OP-16 7,100・EB-04 11,000・EB-03 10,500・'
             'PRB-02 8,600・EB-02 20,100・PRB-01 17,800・EB-01 17,800・OP-05 38,100・OP-01 28,600・'
             'HEROINES PRECIOUS 12,500が据え置きです。'
             '全種「減額なし」で、表示は状態Sの価格。10万円以上で送料無料・到着日振込・承認時価格保証。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-08 16:00 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件取得。各カードの「減額なし」表示と¥価格を埋め込みJSONの状態S価格と1件ずつ照合。'
    'ハドウシーカー6,800・アビスアイ6,500・ニンジャスピナー6,500・メガブレイブ6,800・'
    'メガシンフォニア6,500・超電ブレイカー23,000・OP-17 7,500／https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
