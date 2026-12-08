# -*- coding: utf-8 -*-
"""2026-12-08 21:50枠: シンソク（郵送）の実ページを再取得して反映。

取得（21:50 JST・curl 実HTML ＋ ブラウザ表示で確認）:
  シンソク ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （192件で5ページ完結、page=6は空）
  シンソク ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （25件・1ページ）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で12,500円を再確認

埋め込みJSONの postal_purchase_price_s（状態S）をブラウザ表示の¥価格と照合し、
追跡31BOX（ポケカ18・ワンピ13）の全てで実ページ一致を確認した。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
SLOT = '12/08 21:50'
NOW = '2026-12-08T21:50:00+09:00'

shinsoku = {
    'hadou': 6800, '30th': 18000, 'stormemerald': 6900, 'abysseye': 6600,
    'ninjaspinner': 6500, 'munikis': 6700, 'megadream': 10500, 'infernox': 13000,
    'megabrave': 6900, 'megasymphonia': 6600, 'blackbolt': 19500, 'whiteflare': 18000,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14600, 'supervolt': 23000,
    'paradise': 14000, 'f151': 39000,
    'op18': 6500, 'eb05': 7600, 'heroinesprecious': 12500, 'op17': 7500,
    'op16': 7100, 'eb04': 11800, 'eb03': 10600, 'prb02': 8600, 'eb02': 20100,
    'prb01': 17700, 'eb01': 17800, 'op05': 38100, 'op01': 28200,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK_PK = 'シンソク 12/08 21:50 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/08 21:50 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/08 21:50 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'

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
            ' 12/08 21:50にポケカBOX192種・ワンピBOX25種を再取得し、アビスアイ6,500→6,600・'
            'メガブレイブ6,800→6,900・メガシンフォニア6,500→6,600・テラスタルフェスex 14,500→14,600・'
            'EB-04 11,000→11,800・EB-03 10,500→10,600へ値上げ、'
            'ストームエメラルダ7,000→6,900・OP-18 6,700→6,500・PRB-01 17,800→17,700・OP-01 28,600→28,200へ値下げ。'
            'ハドウシーカー6,800・30th 18,000・151 39,000・HEROINES PRECIOUS 12,500は据え置き。')

N = {
    'id': 'notice-1208-2150-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 21:50：アビスアイ6,600で買取EXPOと同額の1位タイ、EB-04は11,000→11,800',
    'body': ('ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件取り直し、10件の値動きを反映しました。'
             '値上げ＝アビスアイ 6,500→6,600円、メガブレイブ 6,800→6,900円、メガシンフォニア 6,500→6,600円、'
             'テラスタルフェスex 14,500→14,600円、EB-04 EGGHEAD CRISIS 11,000→11,800円、'
             'EB-03 Heroines Edition 10,500→10,600円。'
             '値下げ＝ストームエメラルダ 7,000→6,900円、OP-18 神の支配 6,700→6,500円、'
             'PRB-01 THE BEST 17,800→17,700円、OP-01 ROMANCE DAWN 28,600→28,200円。'
             '1位が動いたのはアビスアイだけで、6,600円で買取EXPO大須（6,600円）と同額の1位タイに入りました。'
             'ほかのBOXは順位据え置きで、ハドウシーカー6,800円が引き続き単独1位（2位は買取ひよこ・ホムラ6,700円）、'
             '30th CELEBRATION 18,000円は買取ひよこ18,200円に次ぐ2位、メガブレイブ6,900円は'
             '買取ひよこ7,200円に次ぐ2位、メガシンフォニア6,600円も買取ひよこ6,700円に次ぐ2位です。'
             'ストームエメラルダ6,900円は買取ひよこ7,200円・ブルロケ7,000円に次ぐ3位に下がりました。'
             'ニンジャスピナー6,500・ムニキスゼロ6,700・MEGAドリームex 10,500・インフェルノX 13,000・'
             'ブラックボルト19,500・ホワイトフレア18,000・ロケット団の栄光18,500・熱風のアリーナ16,000・'
             '超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000、'
             'ワンピはEB-05 7,600・OP-17 7,500・OP-16 7,100・PRB-02 8,600・EB-02 20,100・EB-01 17,800・'
             'OP-05 38,100・HEROINES PRECIOUS 12,500が据え置きです。'
             '全種「減額なし」で、表示は状態Sの価格（10万円以上で送料無料・到着日振込・承認時価格保証）。'
             '他店との順位はハナトレに本日取得済みの価格との比較です。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-08 21:50 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件取得。各カードの「減額なし」表示と¥価格を埋め込みJSONの状態S価格および'
    'ブラウザ表示と1件ずつ照合。アビスアイ6,600・メガブレイブ6,900・メガシンフォニア6,600・'
    'テラスタルフェスex 14,600・EB-04 11,800・EB-03 10,600・ストームエメラルダ6,900・OP-18 6,500・'
    'PRB-01 17,700・OP-01 28,200・ハドウシーカー6,800・30th 18,000／https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
