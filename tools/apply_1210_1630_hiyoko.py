# -*- coding: utf-8 -*-
"""2026-12-10 16:33枠: 買取ひよこ（郵送）のX投稿を反映。

1) 16:17 JST 価格更新ポスト（画像1枚つき）
   https://x.com/kaitorihiyoko/status/2130924791771115887
   30th CELEBRATION BOX（シュリンクあり）19,100円／（なし）17,200円／1パック 380円（10パックから）
2) 同日 13:52 JST「本日の買取価格」表（添付画像4枚を原寸DL→4倍拡大で1件ずつ目視照合）
   https://x.com/kaitorihiyoko/status/2130888275607048640
   ポケカBOX https://pbs.twimg.com/media/HZJvlcEbMAANChF.png
   ポケカその他 https://pbs.twimg.com/media/HZJvlcBaMAAukst.png
   ワンピBOX https://pbs.twimg.com/media/HZJvlcAbAAE-f8H.png
   その他カード https://pbs.twimg.com/media/HZJvlcDaAAAnyHD.png
3) 同日 13:59 JST ハドウシーカー買取強化ポスト
   https://x.com/kaitorihiyoko/status/2130890167099744543
   BOX（あり）6,600円／（なし）6,200円／1パック 110円

表は「BOX買取価格」欄に シュリンク付き/なし を併記（例 6600/6200）、単価のみの行はシュリンクあり。
追跡31BOXのうち本表で値を確認できた行を反映し、表の後に出た更新ポストで
30th CELEBRATION（16:17）とハドウシーカー（13:59）を上書きした。
"""
import json
import pathlib
from datetime import datetime, timezone, timedelta

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 16:17'
NOW = datetime.now(timezone(timedelta(hours=9))).isoformat(timespec='seconds')

U_POST = 'https://x.com/kaitorihiyoko/status/2130924791771115887'
U_TBL = 'https://x.com/kaitorihiyoko/status/2130888275607048640'
U_HADOU = 'https://x.com/kaitorihiyoko/status/2130890167099744543'

NOTE_TBL = '買取ひよこ X 12/10 13:52「本日の買取価格」表（画像4枚を原寸DL→4倍拡大で商品名列と価格を1件ずつ目視照合／BOX単価のみはシュリンクあり）'
NOTE_1617 = '買取ひよこ X 12/10 16:17 価格更新ポスト（30th CELEBRATION BOX シュリンクあり19,100・なし17,200・パック380円／10パックから）'
NOTE_HADOU = '買取ひよこ X 12/10 13:59 ハドウシーカー買取強化ポスト（BOX シュリンクあり6,600・なし6,200・パック110円）'

# 13:52表のポケカBOX（シュリンクあり / なし）
pk = {
    'hadou': (6600, 6200),
    '30th': (18700, 17000),
    'stormemerald': (7500, None),
    'abysseye': (6800, None),
    'ninjaspinner': (6700, None),
    'munikis': (6900, None),
    'megadream': (11100, None),
    'infernox': (15900, None),
    'megabrave': (7800, None),
    'megasymphonia': (7600, None),
    'blackbolt': (19000, None),
    'whiteflare': (18500, None),
    'rocket': (18500, None),
    'heatwave': (16000, None),
    'terastal': (14300, None),
    'supervolt': (24500, None),
    'paradise': (14000, None),
    'f151': (37500, 37500),
}
op = {
    'op01': 30500, 'op05': 39000, 'op16': 8000, 'op17': 8400, 'op18': 7300,
    'eb01': 20000, 'eb02': 23500, 'eb03': 10800, 'eb04': 12700, 'eb05': 8700,
    'prb01': 18000, 'prb02': 8500,
    'heroinesprecious': 15300,
}

OVERRIDE = {
    ('30th', 'sealed'): (19100, U_POST, NOTE_1617),
    ('30th', 'opened'): (17200, U_POST, NOTE_1617),
    ('hadou', 'sealed'): (6600, U_HADOU, NOTE_HADOU),
    ('hadou', 'opened'): (6200, U_HADOU, NOTE_HADOU),
}

changes = []
touched = set()
for b in d['boxes']:
    bid = b['id']
    want = pk.get(bid)
    if want is None:
        continue
    for o in b['offers']:
        if o.get('storeId') != 'hiyoko' or o.get('type') != 'buy':
            continue
        cond = o.get('cond') or 'sealed'
        new = want[0] if cond == 'sealed' else (want[1] if cond == 'opened' else None)
        if new is None:
            continue
        ov = OVERRIDE.get((bid, cond))
        if ov:
            new = ov[0]
        if o['price'] != new:
            changes.append((bid, b['name'], cond, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        if ov:
            o['sourceUrl'] = ov[1]
            o['note'] = ov[2]
        else:
            o['sourceUrl'] = U_TBL
            o['note'] = NOTE_TBL
    touched.add(bid)

if set(pk) - touched:
    raise SystemExit(f'pokeca boxes without offer: {sorted(set(pk) - touched)}')

op_touched = set()
for b in d['boxes']:
    if b['id'] not in op:
        continue
    for o in b['offers']:
        if o.get('storeId') != 'hiyoko' or o.get('type') != 'buy':
            continue
        new = op[b['id']]
        if o['price'] != new:
            changes.append((b['id'], b['name'], o.get('cond'), o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_TBL
        o['note'] = NOTE_TBL
    op_touched.add(b['id'])

if set(op) - op_touched:
    raise SystemExit(f'one-piece boxes without offer: {sorted(set(op) - op_touched)}')


def rank(box_id, cond='sealed'):
    b = next(x for x in d['boxes'] if x['id'] == box_id)
    rows = sorted([(o['price'], o['storeId']) for o in b['offers']
                   if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond],
                  reverse=True)
    return rows


for bid in ['30th', 'hadou', 'megabrave', 'megasymphonia', 'abysseye', 'stormemerald',
            'munikis', 'megadream', 'infernox', 'op16', 'heroinesprecious']:
    print(bid, 'sealed', rank(bid)[:5])
print('30th opened', rank('30th', 'opened')[:5])
print('hadou opened', rank('hadou', 'opened')[:5])

for s in d['stores']:
    if s['id'] != 'hiyoko':
        continue
    s['lastChecked'] = TODAY
    s['note'] = (
        '郵送買取専門（店頭なし・全国対応）。公式LINEで「予約」と商品名・数量・価格を送り、'
        '予約番号の返信後に発送する方式。商品到着の翌日から3営業日以内に振込（平均1.2日実績）。'
        'パック買取は各10パックから。'
        '12/10は13:52に「本日の買取価格」表（ポケカBOX・ポケカその他・ワンピBOX・その他カードの画像4枚）が出て、'
        '13:59にハドウシーカーの買取強化ポスト（BOX 6,600/6,200・パック110）、'
        '16:17に30th CELEBRATIONの価格更新ポスト（BOX 19,100/17,200・パック380）。'
        '同日表のBOX価格は、ハドウシーカー6,600/6,200・30th 18,700/17,000・ストームエメラルダ7,500・'
        'アビスアイ6,800・ニンジャスピナー6,700・ムニキスゼロ6,900・MEGAドリームex 11,100・'
        'インフェルノX 15,900・メガブレイブ7,800・メガシンフォニア7,600・ブラックボルト19,000・'
        'ホワイトフレア18,500・ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・'
        '超電ブレイカー24,500・楽園ドラゴーナ14,000・151 37,500、'
        'ワンピはOP-17 8,400・OP-18 7,300・OP-16 8,000・EB-05 8,700・EB-03 10,800・'
        'HEROINES PRECIOUS 15,300ほか。'
        'パックは30th 380・ハドウシーカー110・MEGAドリームex 480・ブラックボルト400・151 1,550・'
        'ストームエメラルダ90・アビスアイ100・ニンジャスピナー100・ムニキスゼロ110・インフェルノX 170・'
        'メガブレイブ90・メガシンフォニア90・ロケット団の栄光200・熱風のアリーナ280・テラスタルフェスex 600・'
        '超電ブレイカー310・楽園ドラゴーナ200（各10パックから）。'
        'BOX単価のみの行はシュリンクありの価格で、30thとハドウシーカーのシュリンクなしは表の併記値です。'
        '表にだけ出ていた未収録SKU＝30th プレミアムデッキセット12,700・30th CELEBRATION FUTURISTIC 47,500・'
        '9種コンプリートセット13,700・30th スペシャルデッキセットMEGA 4,400・バトルパートナーズ8,800・'
        'ステラミラクル9,700など。')

N = {
    'id': 'notice-1210-1617-hiyoko',
    'date': SLOT,
    'shop': '買取ひよこ🐣（郵送）',
    'storeId': 'hiyoko',
    'game': '',
    'title': 'ひよこ 12/10 16:17：30th CELEBRATION BOX 19,100円で単独1位（パック380円）、メガブレイブ7,800・メガシンフォニア7,600・アビスアイ6,800も値上がり、ハドウシーカーは6,600へ値下げ',
    'body': (
        '16:17の価格更新ポストで、30th CELEBRATION BOXがシュリンクあり19,000→19,100円・なし17,000→17,200円（パック370→380円）になりました。'
        'シュリンクありは2位タイの買取サムライ・シンソク・ブルロケ秋葉原18,500円に600円差をつけて単独1位です。'
        'あわせて、13:52の「本日の買取価格」表（画像4枚を原寸で落として4倍拡大・1件ずつ目視照合）に合わせて、ひよこの追跡BOXを12/10の表価格へ揃えました。'
        '値上がりは、メガブレイブ 7,400→7,800円（シンソク7,500・ブルロケ7,500を抜いて単独1位）、'
        'メガシンフォニア 6,800→7,600円（シンソク7,200を抜いて単独1位）、'
        'アビスアイ 6,300→6,800円（シンソク7,200・ブルロケ7,100に次ぐ3位へ）、'
        'インフェルノX 15,700→15,900円（単独1位のまま）、'
        'MEGAドリームex 11,000→11,100円（シンソク10,800を上回って単独1位）、'
        'ムニキスゼロ 6,800→6,900円（6位）、ストームエメラルダ 7,400→7,500円（単独1位のまま）。'
        'ハドウシーカーは13:59の強化ポストでBOX 6,800→6,600円／シュリンクなし6,300→6,200円（パック120→110円）へ値下げし、'
        'BOXは1位タイ（買取EXPO大須・買取番長6,800）から4位タイ（シンソク・買取サムライ・ラントゥ・ネクストジェン・海峡通信と同額）へ後退、'
        'シュリンクなし6,200円はラントゥと同額の1位タイです。'
        'ワンピはOP-16 決戦の刻 7,700→8,000円（単独1位）とHEROINES PRECIOUS 15,000→15,300円（単独1位）が値上がり、'
        'OP-17 8,400・OP-18 7,300・EB-05 8,700・EB-03 10,800・OP-01 30,500・OP-05 39,000・EB-01 20,000・'
        'EB-02 23,500・EB-04 12,700・PRB-01 18,000・PRB-02 8,500は据え置きです。'
        'ポケカはブラックボルト19,000・ホワイトフレア18,500・ロケット団の栄光18,500・熱風のアリーナ16,000・'
        'テラスタルフェスex 14,300・超電ブレイカー24,500・楽園ドラゴーナ14,000・151 37,500・ニンジャスピナー6,700が据え置きです。'
        'パックは30th 380円、ハドウシーカー110円、MEGAドリームex 480円、ブラックボルト400円、151 1,550円など（各10パックから）。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    '買取ひよこ X @kaitorihiyoko 12/10 16:17 価格更新ポスト（30th CELEBRATION BOX シュリンクあり19,100円・なし17,200円・1パック380円／10パックから。'
    '添付画像1枚は強化品の告知画像で、価格は本文記載を採用／https://x.com/kaitorihiyoko/status/2130924791771115887）')
d['meta']['sources'].insert(
    1,
    '買取ひよこ X @kaitorihiyoko 12/10 13:52「本日の買取価格」表（画像4枚をpbs.twimg.comから原寸DL→4倍拡大で1枚ずつ目視照合。'
    'ポケカBOX表＝ハドウシーカー6,600／6,200・30th CELEBRATION 18,700／17,000・ストームエメラルダ7,500・'
    'アビスアイ6,800・ニンジャスピナー6,700・ムニキスゼロ6,900・MEGAドリームex 11,100・インフェルノX 15,900・'
    'メガブレイブ7,800・メガシンフォニア7,600・ブラックボルト19,000・ホワイトフレア18,500・'
    'ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・超電ブレイカー24,500・'
    '楽園ドラゴーナ14,000・151 37,500／ワンピBOX表＝OP-01 30,500・OP-05 39,000・OP-16 8,000・OP-17 8,400・'
    'OP-18 7,300・EB-01 20,000・EB-02 23,500・EB-03 10,800・EB-04 12,700・EB-05 8,700・PRB-01 18,000・'
    'PRB-02 8,500・HEROINES PRECIOUS 15,300。BOX単価のみの行はシュリンクあり。'
    '30thは16:17ポスト、ハドウシーカーは13:59ポストの値で上書き／'
    'https://x.com/kaitorihiyoko/status/2130888275607048640）')
d['meta']['sources'].insert(
    2,
    '買取ひよこ X @kaitorihiyoko 12/10 13:59 ハドウシーカー買取強化ポスト（BOX シュリンクあり6,600円・なし6,200円・1パック110円／10パックから／'
    'https://x.com/kaitorihiyoko/status/2130890167099744543）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
