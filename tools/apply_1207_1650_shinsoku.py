# -*- coding: utf-8 -*-
"""2026-12-07 16:50枠: シンソク（郵送）の実ページを再取得して反映。

取得（16:50 JST・curl 実HTML）:
  シンソク ポケカBOX   https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （217件中BOX 192件）
  シンソク ワンピBOX   https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （25件）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で12,500円を再確認

HTML埋め込みJSONの postal_purchase_price_s（状態S）とカード表示の¥表記を照合済み。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-07'
SLOT = '12/07 16:50'
NOW = '2026-12-07T16:52:00+09:00'

shinsoku = {
    'hadou': 6700, '30th': 17500, 'stormemerald': 6800, 'abysseye': 6100,
    'ninjaspinner': 6000, 'munikis': 6500, 'megadream': 10500, 'infernox': 13000,
    'megabrave': 6400, 'megasymphonia': 6000, 'blackbolt': 19500, 'whiteflare': 18000,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14300, 'supervolt': 23600,
    'paradise': 14000, 'f151': 39000,
    'op18': 6600, 'eb05': 7600, 'heroinesprecious': 12500, 'op17': 7300,
    'op16': 7100, 'eb04': 11000, 'eb03': 10600, 'prb02': 8600, 'eb02': 20100,
    'prb01': 18000, 'eb01': 17800, 'op05': 38100, 'op01': 28600,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK_PK = 'シンソク 12/07 16:50 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/07 16:50 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/07 16:50 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'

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
            ' 12/07 16:50にポケカBOX192種・ワンピBOX25種を再取得し、ブラックボルト19,500・'
            'ホワイトフレア18,000・テラスタルフェスex 14,300へ値下げ、OP-18 6,600・EB-05 7,600・'
            'OP-17 7,300・OP-16 7,100へ値上げ。HEROINES PRECIOUSは12,500で据え置き。')

N = {
    'id': 'notice-1207-1650-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 16:50：ブラックボルト19,500・ホワイトフレア18,000へ値下げ',
    'body': ('ポケカBOX192種・ワンピBOX25種を全件再取得し、7件の値動きを反映しました。'
             '値下げ＝ブラックボルト 20,000→19,500円、ホワイトフレア 18,500→18,000円、'
             'テラスタルフェスex 14,600→14,300円（通常版の価格。デラックス版はブラックボルト21,000・'
             'ホワイトフレア18,000で別商品です）。'
             '値上げ＝OP-18 神の支配 6,000→6,600円、EB-05 Heroines Edition vol.2 7,000→7,600円、'
             'OP-17 世界最強の戦士 7,000→7,300円、OP-16 決戦の刻 7,000→7,100円。'
             'ハドウシーカー6,700・30th 17,500・ストームエメラルダ6,800・アビスアイ6,100・'
             'ニンジャスピナー6,000・ムニキスゼロ6,500・MEGAドリームex 10,500・151 39,000・'
             '超電ブレイカー23,600・HEROINES PRECIOUS 12,500・OP-05 38,100・EB-02 20,100は据え置きです。'
             '全種「減額なし」で、表示は状態Sの価格。10万円以上で送料無料・到着日振込・承認時価格保証。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-07 16:50 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件取得。埋め込みJSONの状態S価格とブラウザ表示を照合。ブラックボルト19,500・'
    'ホワイトフレア18,000・テラスタルフェスex 14,300・OP-18 6,600・EB-05 7,600・OP-17 7,300・OP-16 7,100／'
    'https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
