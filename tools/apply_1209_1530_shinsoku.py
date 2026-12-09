# -*- coding: utf-8 -*-
"""2026-12-09 15:30枠: シンソク（郵送）の実ページを再取得して反映。

取得（15:31〜15:33 JST・curl 実HTML ＋ ブラウザ表示DOMで確認）:
  ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （BOX 192件・5ページ完結）
  ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （BOX 25件・1ページ）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で再確認
  PSA10 鑑定品 https://shinsoku-tcg.com/yuso-kaitori?type=PSA&page=1..20 （ポケモン鑑定品790件）

埋め込みJSONの postal_purchase_price_s（状態S）を実ページの¥表示と突合
（ハドウシーカー¥6,600・アセロラSR仕様395/SM-P PSA10 ¥2,700,000・マリオピカチュウ294/XY-P PSA10 ¥4,400,000 を
ブラウザ表示で直接確認）。追跡31BOXは全件「減額なし」（is_full_amount_flag=true）、
PSAは tags に psa10 が付く個体のみを照合し、PSA9・未鑑定シングルは別商品として除外した。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 15:30'
NOW = '2026-12-09T15:40:00+09:00'

shinsoku = {
    'hadou': 6600, '30th': 18000, 'stormemerald': 7000, 'abysseye': 6700,
    'ninjaspinner': 6500, 'munikis': 6900, 'megadream': 10600, 'infernox': 13000,
    'megabrave': 7100, 'megasymphonia': 6800, 'blackbolt': 19300, 'whiteflare': 18000,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14600, 'supervolt': 23000,
    'paradise': 14000, 'f151': 39000,
    'op18': 6500, 'eb05': 7600, 'heroinesprecious': 12500, 'op17': 7500,
    'op16': 7100, 'eb04': 11800, 'eb03': 10500, 'prb02': 8600, 'eb02': 20100,
    'prb01': 17700, 'eb01': 17800, 'op05': 38100, 'op01': 28200,
}

psa = {
    'psa-sk-lillie-397': 9000000,
    'psa-sk-royalmask-085': 10000000,
    'psa-sk-acerola-395': 2700000,
    'psa-sk-acerola-056': 1340000,
    'psa-sk-lillie-119': 2010000,
    'psa-sk-guzma-396': 270000,
    'psa-sk-mallow-055': 128000,
    'psa-sk-lana-118': 195000,
    'psa-sk-erika-190': 164000,
    'psa-sk-erika-107': 38600,
    'psa-lillie-moon': 1030000,
    'psa-alola-friends': 468000,
    'psa-lusamine-120': 360000,
    'psa-lusamine-055': 229000,
    'psa-lisia-104': 216000,
    'psa-sightseer-192': 215000,
    'psa-pikachu-279': 4400000,
    'psa-mario-pikachu-294': 4400000,
    'psa-luigi-pikachu-296': 2400000,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_SK_PSA = 'https://shinsoku-tcg.com/yuso-kaitori?type=PSA'
NOTE_SK_PK = 'シンソク 12/09 15:30 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/09 15:30 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/09 15:30 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'
NOTE_SK_PSA = 'シンソク 12/09 15:30 PSA10買取（鑑定品一覧・減額なし／郵送可・型番とPSA10タグで照合）'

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
        o['source'] = 'actual'
        o['note'] = (NOTE_SK_OP_OTHER if bid == 'heroinesprecious'
                     else NOTE_SK_PK if b['game'] == 'pokeca' else NOTE_SK_OP)
        touched.add(bid)

if set(shinsoku) - touched:
    raise SystemExit(f'boxes without offer: {sorted(set(shinsoku) - touched)}')

psa_changes = []
psa_touched = set()
for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if c['id'] not in psa:
            raise SystemExit(f'unmapped shinsoku psa card: {c["id"]}')
        new = psa[c['id']]
        if o['price'] != new:
            psa_changes.append((f"{c['name']} {c['code']}", o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['sourceUrl'] = U_SK_PSA
        o['source'] = 'actual'
        o['note'] = NOTE_SK_PSA
        psa_touched.add(c['id'])

if set(psa) - psa_touched:
    raise SystemExit(f'psa cards without offer: {sorted(set(psa) - psa_touched)}')

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/09 15:30にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10鑑定品を再取得。'
            'BOXはハドウシーカー6,800→6,600円の1件のみ変動（ほか30BOXとHEROINES PRECIOUS 12,500は据え置き）。'
            'これでハドウシーカーは買取番長6,800円の単独1位になり、シンソク6,600円は'
            '海峡通信・ラントゥ・ネクストジェン・買取サムライと同額の4位タイへ。'
            'PSA10は19枚を鑑定品一覧（PSA10タグ・減額なし）で照合し17枚が変動、'
            'アセロラ395 2,700,000・スイレン118 195,000・エリカのおもてなし190 164,000が値上げ、'
            'マリオピカチュウ294 4,400,000・ピカチュウ(20th)279 4,400,000・アローラの仲間たち401 468,000が値下げ。')

N = {
    'id': 'notice-1209-1530-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 15:30：ハドウシーカー6,800→6,600円で1位タイ→4位タイ、PSA10も19枚中17枚が変動',
    'body': ('ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10鑑定品19枚を全件取り直しました。'
             'BOXはハドウシーカーが6,800→6,600円と下がった1件だけで、'
             '30th CELEBRATION 18,000・ストームエメラルダ7,000・アビスアイ6,700・ニンジャスピナー6,500・'
             'ムニキスゼロ6,900・MEGAドリームex 10,600・インフェルノX 13,000・メガブレイブ7,100・'
             'メガシンフォニア6,800・ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,500・'
             '熱風のアリーナ16,000・テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・'
             '151 39,000、ワンピはOP-18 6,500・EB-05 7,600・OP-17 7,500・OP-16 7,100・EB-04 11,800・'
             'EB-03 10,500・PRB-02 8,600・EB-02 20,100・PRB-01 17,700・EB-01 17,800・OP-05 38,100・'
             'OP-01 28,200・HEROINES PRECIOUS 12,500は据え置きです。'
             'ハドウシーカーは6,800円で買取番長と同額の1位タイだったところから、'
             '6,600円で海峡通信・ラントゥ・ネクストジェン・買取サムライと同額の4位タイへ下がり、'
             '1位は買取番長6,800円の単独1位になりました（2位タイは買取ひよこ・ホムラ秋葉原6,700円）。'
             'PSA10はアセロラ#395 2,650,000→2,700,000円（3位タイへ）、リーリエ#119 1,940,000→2,010,000円、'
             'スイレン#118 180,000→195,000円、エリカのおもてなし#190 149,000→164,000円、'
             'リーリエ#066 1,020,000→1,030,000円、ルザミーネ#055 226,000→229,000円、'
             'かんこうきゃく#192 214,000→215,000円が値上げ。'
             '値下げはアセロラ#056 1,400,000→1,340,000円、グズマ#396 300,000→270,000円、'
             'マオ#055 140,000→128,000円、エリカのおもてなし#107 44,200→38,600円、'
             'アローラの仲間たち#401 505,000→468,000円、ルザミーネ#120 373,000→360,000円、'
             'ルチア#104 220,000→216,000円、ピカチュウ(20thアニバーサリー)#279 4,600,000→4,400,000円、'
             'マリオピカチュウ#294 4,770,000→4,400,000円、ルイージピカチュウ#296 2,460,000→2,400,000円です。'
             'リーリエ#397 9,000,000円とロイヤルマスク#085 10,000,000円は据え置き。'
             'PSA10は鑑定品一覧のPSA10タグが付いた個体だけを型番で照合していて、PSA9や未鑑定のシングルは別商品として数えていません。'
             '価格は状態S（10万円以上で送料無料・到着日振込・承認時価格保証）。'
             '他店との順位はハナトレに本日取得済みの価格との比較です。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-09 15:31〜15:33 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件、HEROINES PRECIOUS（未開封OTHER）12,500円を検索で、'
    'PSA10鑑定品は?type=PSA&page=1〜20のポケモン790件からPSA10タグ×型番一致の19枚を照合。'
    '埋め込みJSONの状態S価格を実ページの¥表示（ハドウシーカー¥6,600・アセロラSR仕様395/SM-P PSA10 ¥2,700,000・'
    'マリオピカチュウ294/XY-P PSA10 ¥4,400,000）とブラウザで直接突合し、追跡31BOXは全件「減額なし」を確認。'
    '変動はBOX1件（ハドウシーカー6,800→6,600）とPSA10 17枚／https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('box changes', len(changes), changes)
print('psa changes', len(psa_changes))
for c in psa_changes:
    print('  ', c)
