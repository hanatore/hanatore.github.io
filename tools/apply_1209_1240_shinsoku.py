# -*- coding: utf-8 -*-
"""2026-12-09 12:40枠: シンソク（郵送）の実ページを再取得して反映。

取得（12:40 JST・curl 実HTML ＋ ブラウザ表示DOMで確認）:
  シンソク ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （BOX 192件・5ページ完結、page=6は空）
  シンソク ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （BOX 25件・1ページ）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で12,500円を再確認

埋め込みJSONの postal_purchase_price_s（状態S）を、画面カードの ¥表示（yk-card__price）と
217BOX全件で突合し、1件も不一致なし。追跡31BOX（ポケカ18・ワンピ13）は全件「減額なし」
（is_full_amount_flag=true）で、ページ表記も確認した。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 12:40'
NOW = '2026-12-09T12:45:00+09:00'

shinsoku = {
    'hadou': 6800, '30th': 18000, 'stormemerald': 7000, 'abysseye': 6700,
    'ninjaspinner': 6500, 'munikis': 6900, 'megadream': 10600, 'infernox': 13000,
    'megabrave': 7100, 'megasymphonia': 6800, 'blackbolt': 19300, 'whiteflare': 18000,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14600, 'supervolt': 23000,
    'paradise': 14000, 'f151': 39000,
    'op18': 6500, 'eb05': 7600, 'heroinesprecious': 12500, 'op17': 7500,
    'op16': 7100, 'eb04': 11800, 'eb03': 10500, 'prb02': 8600, 'eb02': 20100,
    'prb01': 17700, 'eb01': 17800, 'op05': 38100, 'op01': 28200,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK_PK = 'シンソク 12/09 12:40 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/09 12:40 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/09 12:40 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'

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
            ' 12/09 12:40にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件再取得し、'
            'アビスアイ6,600→6,700・メガシンフォニア6,600→6,800・ムニキスゼロ6,700→6,900・'
            'メガブレイブ6,900→7,100・ストームエメラルダ6,900→7,000・MEGAドリームex 10,500→10,600へ値上げ、'
            'ブラックボルト19,500→19,300・EB-03 10,600→10,500へ値下げ。'
            'ハドウシーカー6,800・30th 18,000・151 39,000・ワンピ他は据え置き。'
            'アビスアイとメガシンフォニアが単独1位、メガドリームexはトレカラウンジ別館と同額の1位タイへ。')

N = {
    'id': 'notice-1209-1240-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 12:40：アビスアイ6,700・メガシンフォニア6,800で単独1位、メガドリームexも10,600で1位タイ',
    'body': ('ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件取り直し、8件の値動きを反映しました。'
             '値上げ＝アビスアイ 6,600→6,700円、メガシンフォニア 6,600→6,800円、ムニキスゼロ 6,700→6,900円、'
             'メガブレイブ 6,900→7,100円、ストームエメラルダ 6,900→7,000円、MEGAドリームex 10,500→10,600円。'
             '値下げ＝ブラックボルト 19,500→19,300円、EB-03 Heroines Edition 10,600→10,500円。'
             '1位が動いたのは3つで、アビスアイは6,600円でブルロケ秋葉原・買取EXPO大須と3店同額だったところから'
             '6,700円で単独1位、メガシンフォニアは買取ひよこ6,700円を抜いて6,800円で単独1位、'
             'メガドリームexは10,600円でトレカラウンジ別館と同額の1位タイ（前は2位）です。'
             'メガブレイブ7,100円は買取ひよこ7,200円に次ぐ2位に上がり、ストームエメラルダ7,000円は'
             'ブルロケ秋葉原7,000円と同額の2位タイ、ムニキスゼロ6,900円は1位フルアヘッド8,000円の4位'
             '（前は買取ひよこ6,700円と同額の6位タイ）です。'
             'ブラックボルト19,300円は9位のまま、EB-03 10,500円は買取番長・買取ひよこ・アムタフ大須と同額の5位タイになりました'
             '（前は10,600円で単独5位、1位はラントゥ・トレカバンク11,000円）。'
             'ハドウシーカー6,800・30th CELEBRATION 18,000・ニンジャスピナー6,500・インフェルノX 13,000・'
             'ホワイトフレア18,000・ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,600・'
             '超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000、'
             'ワンピはOP-18 6,500・EB-05 7,600・OP-17 7,500・OP-16 7,100・EB-04 11,800・PRB-02 8,600・'
             'EB-02 20,100・PRB-01 17,700・EB-01 17,800・OP-05 38,100・OP-01 28,200・'
             'HEROINES PRECIOUS 12,500が据え置きです。'
             '追跡31BOXはすべて「減額なし」表示で、価格は状態S（10万円以上で送料無料・到着日振込・承認時価格保証）。'
             '他店との順位はハナトレに本日取得済みの価格との比較です。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-09 12:40 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件取得。BOX217件の埋め込みJSON状態S価格と画面カードの¥表示が全件一致することを確認し、'
    '全件「減額なし」フラグを確認。アビスアイ6,700・メガシンフォニア6,800・ムニキスゼロ6,900・'
    'メガブレイブ7,100・ストームエメラルダ7,000・MEGAドリームex 10,600・ブラックボルト19,300・EB-03 10,500・'
    'ハドウシーカー6,800・30th 18,000・151 39,000・HEROINES PRECIOUS 12,500／https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
