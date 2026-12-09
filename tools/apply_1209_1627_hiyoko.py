# -*- coding: utf-8 -*-
"""2026-12-09 16:33枠: 買取ひよこ（郵送）のX投稿を反映。

1) 16:27 JST の価格更新ポスト（本文のみ・画像なし）
   https://x.com/kaitorihiyoko/status/2130565088054841396
   30th CELEBRATION BOX BOX 19,000円 / パック 370円
2) 同日 13:10 JST「本日の買取価格」表（添付画像4枚を原寸DL→目視照合）
   https://x.com/kaitorihiyoko/status/2130515301897031799
   ポケカBOX表 https://pbs.twimg.com/media/HZEcXOabsAAojpK.png
   ポケカその他 https://pbs.twimg.com/media/HZEcXORaEAArpPf.png
   ワンピBOX   https://pbs.twimg.com/media/HZEcXOJbsAAGUWP.png
   その他カード https://pbs.twimg.com/media/HZEcXONaUAAmALh.png

表は「BOX買取価格」欄に シュリンク付き/なし を併記（例 6800/6300）、
単価のみの行はシュリンクありの価格。追跡31BOXのうち本表で値を確認できた行を反映し、
16:27ポストが上書きする30th CELEBRATION（シュリンクあり）だけ19,000円とした。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 16:27'
NOW = '2026-12-09T16:45:00+09:00'

U_POST = 'https://x.com/kaitorihiyoko/status/2130565088054841396'
U_TBL = 'https://x.com/kaitorihiyoko/status/2130515301897031799'

NOTE_TBL = '買取ひよこ X 12/09 13:10「本日の買取価格」表（画像4枚を原寸DL→商品名列と価格を1件ずつ目視照合／BOX単価のみはシュリンクあり）'
NOTE_1627 = '買取ひよこ X 12/09 16:27 買取価格更新（30th CELEBRATION BOX 19,000・パック370）'

# 13:10表のポケカBOX（シュリンクあり / なし）
pk = {
    'hadou': (6800, 6300),
    '30th': (18700, 17000),
    'stormemerald': (7400, None),
    'abysseye': (6300, None),
    'ninjaspinner': (6700, None),
    'munikis': (6800, None),
    'megadream': (11000, None),
    'infernox': (15700, None),
    'megabrave': (7400, None),
    'megasymphonia': (6800, None),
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
    'op01': 30500, 'op05': 39000, 'op16': 7700, 'op17': 8400, 'op18': 7300,
    'eb01': 20000, 'eb02': 23500, 'eb03': 10800, 'eb04': 12700, 'eb05': 8700,
    'prb01': 18000, 'prb02': 8500,
    'heroinesprecious': 15000,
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
        new = None
        if cond == 'sealed':
            new = want[0]
        elif cond == 'opened':
            new = want[1]
        if new is None:
            continue
        if o['price'] != new:
            changes.append((b['name'], cond, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        if bid == '30th' and cond == 'sealed':
            # 16:27ポストが 18,700 → 19,000 に上書き
            o['price'] = 19000
            o['sourceUrl'] = U_POST
            o['note'] = NOTE_1627
            if new != 19000:
                changes.append((b['name'], cond, new, 19000))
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
            changes.append((b['name'], o.get('cond'), o['price'], new))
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


for bid in ['30th', 'megadream', 'infernox', 'megabrave', 'hadou', 'stormemerald',
            'megasymphonia', 'abysseye', 'op17', 'op18', 'op16', 'eb05']:
    print(bid, rank(bid)[:4])

for s in d['stores']:
    if s['id'] != 'hiyoko':
        continue
    s['lastChecked'] = TODAY
    s['note'] = (
        '郵送買取専門（店頭なし・全国対応）。公式LINEで「予約」と商品名・数量・価格を送り、'
        '予約番号の返信後に発送する方式。商品到着の翌日から3営業日以内に振込（平均1.2日実績）。'
        'パック買取は各10パックから。'
        '12/09は13:10に「本日の買取価格」表（ポケカBOX・ポケカその他・ワンピBOX・その他カードの画像4枚）が出て、'
        '16:27に30th CELEBRATIONの価格更新ポスト（BOX 19,000・パック370）。'
        '同日表のBOX価格は、ハドウシーカー6,800/6,300・30th 18,700/17,000・ストームエメラルダ7,400・'
        'アビスアイ6,300・ニンジャスピナー6,700・ムニキスゼロ6,800・MEGAドリームex 11,000・'
        'インフェルノX 15,700・メガブレイブ7,400・メガシンフォニア6,800・ブラックボルト19,000・'
        'ホワイトフレア18,500・ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・'
        '超電ブレイカー24,500・楽園ドラゴーナ14,000・151 37,500、'
        'ワンピはOP-17 8,400・OP-18 7,300・OP-16 7,700・EB-05 8,700・EB-03 10,800・'
        'HEROINES PRECIOUS 15,000ほか。'
        'パックは30th 370・ハドウシーカー120・MEGAドリームex 480・ブラックボルト400・151 1,550・'
        'ストームエメラルダ80・アビスアイ100・ニンジャスピナー100・ムニキスゼロ110・インフェルノX 170・'
        'メガブレイブ90・メガシンフォニア90・ロケット団の栄光200・熱風のアリーナ280・テラスタルフェスex 600・'
        '超電ブレイカー310・楽園ドラゴーナ200（各10パックから）。'
        'BOX単価のみの行はシュリンクありの価格で、30thのシュリンクなし17,000は表の併記値です。')

N = {
    'id': 'notice-1209-1627-hiyoko',
    'date': SLOT,
    'shop': '買取ひよこ🐣（郵送）',
    'storeId': 'hiyoko',
    'game': '',
    'title': 'ひよこ 16:27：30th CELEBRATION BOX 19,000円で単独1位、MEGAドリームex 11,000・インフェルノX 15,700も単独1位',
    'body': (
        '16:27の価格更新ポストで30th CELEBRATION BOXが19,000円（パック370円）になり、'
        '買取番長18,200円を抜いて単独1位（前は同額の1位タイ）になりました。'
        'あわせて、13:10の「本日の買取価格」表（画像4枚を原寸で落として1件ずつ目視照合）に合わせて、'
        'ひよこの追跡BOXを12/09の表価格へ揃えています。'
        '値上がりは、MEGAドリームex 10,000→11,000円（シンソク10,700を抜いて単独1位）、'
        'インフェルノX 14,000→15,700円（カードショップらいおん15,000を抜いて単独1位）、'
        'メガブレイブ 7,200→7,400円（シンソク7,200を抜いて単独1位）、'
        'ハドウシーカー 6,700→6,800円／シュリンクなし6,100→6,300円（買取番長6,800と同額の1位タイ）、'
        'ストームエメラルダ 7,200→7,400円（単独1位のまま差を広げる）、'
        'メガシンフォニア 6,700→6,800円（ブルロケ6,800と同額の2位タイ）、'
        'アビスアイ 6,000→6,300円、ニンジャスピナー 6,500→6,700円、ムニキスゼロ 6,700→6,800円です。'
        'ワンピはOP-17 6,300→8,400円（買取番長8,000を抜いて単独1位）、OP-18 6,400→7,300円（買取EXPO 7,100を抜いて単独1位）、'
        'OP-16 7,000→7,700円（買取番長7,500を抜いて単独1位）、EB-05 8,500→8,700円（1位のまま）、'
        'EB-03 10,500→10,800円、HEROINES PRECIOUS 14,500→15,000円です。'
        '値下がりは、テラスタルフェスex 14,500→14,300円、超電ブレイカー 25,000→24,500円の2件。'
        'ブラックボルト19,000・ホワイトフレア18,500・ロケット団の栄光18,500・熱風のアリーナ16,000・'
        '楽園ドラゴーナ14,000・151 37,500と、ワンピのOP-01 30,500・OP-05 39,000・EB-01 20,000・'
        'EB-02 23,500・EB-04 12,700・PRB-01 18,000・PRB-02 8,500は据え置きです。'
        'パックは30th 370円、ハドウシーカー120円、MEGAドリームex 480円、ブラックボルト400円、151 1,550円など（各10パックから）。'
        'ひよこは表の投稿後に価格更新ポストを別に出すことがあるので、次の枠も新しい投稿まで追います。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    '買取ひよこ X @kaitorihiyoko 12/09 16:27 価格更新ポスト（30th CELEBRATION BOX 19,000円・パック370円、'
    '本文のみで画像添付なし／https://x.com/kaitorihiyoko/status/2130565088054841396）')
d['meta']['sources'].insert(
    1,
    '買取ひよこ X @kaitorihiyoko 12/09 13:10「本日の買取価格」表（画像4枚をpbs.twimg.comから原寸DL→1枚ずつ目視照合。'
    'ポケカBOX表＝ハドウシーカー6,800／6,300・30th CELEBRATION 18,700／17,000・ストームエメラルダ7,400・'
    'アビスアイ6,300・ニンジャスピナー6,700・ムニキスゼロ6,800・MEGAドリームex 11,000・インフェルノX 15,700・'
    'メガブレイブ7,400・メガシンフォニア6,800・ブラックボルト19,000・ホワイトフレア18,500・'
    'ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・超電ブレイカー24,500・'
    '楽園ドラゴーナ14,000・151 37,500／ワンピBOX表＝OP-01 30,500・OP-05 39,000・OP-16 7,700・OP-17 8,400・'
    'OP-18 7,300・EB-01 20,000・EB-02 23,500・EB-03 10,800・EB-04 12,700・EB-05 8,700・PRB-01 18,000・'
    'PRB-02 8,500・HEROINES PRECIOUS 15,000。BOX単価のみの行はシュリンクあり。'
    '30thシュリンクありのみ16:27ポストの19,000円で上書き／'
    'https://x.com/kaitorihiyoko/status/2130515301897031799）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
