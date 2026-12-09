# -*- coding: utf-8 -*-
"""2026-12-09 16:00枠: シンソク（郵送）の実ページを再取得して反映。

取得（16:03〜16:05 JST・curl 実HTML。価格は各商品カードの¥表示と
埋め込みJSONの postal_purchase_price_s（状態S）を全件突合し、不一致0件）:
  ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （BOX 192件・5ページ完結）
  ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （BOX 25件・1ページ）
  HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → ?q=HEROINES+PRECIOUS で再確認（12,500）
  PSA10 鑑定品 https://shinsoku-tcg.com/yuso-kaitori?type=PSA&page=1..20 （鑑定品790件・うちPSA10タグ643件）

追跡31BOXは全件「減額なし」（is_full_amount_flag=true、HEROINES PRECIOUSは未開封OTHER）。
PSAは tags に psa10 が付く個体のみを型番一致で照合（PSA9・未鑑定シングルは別商品として除外）。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-09'
SLOT = '12/09 16:00'
NOW = '2026-12-09T16:05:00+09:00'

shinsoku = {
    'hadou': 6600, '30th': 18000, 'stormemerald': 7000, 'abysseye': 6800,
    'ninjaspinner': 6500, 'munikis': 6900, 'megadream': 10700, 'infernox': 13000,
    'megabrave': 7200, 'megasymphonia': 6900, 'blackbolt': 19300, 'whiteflare': 18000,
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
NOTE_SK_PK = 'シンソク 12/09 16:00 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = 'シンソク 12/09 16:00 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = 'シンソク 12/09 16:00 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／検索で実ページ照合）'
NOTE_SK_PSA = 'シンソク 12/09 16:00 PSA10買取（鑑定品一覧・減額なし／郵送可・型番とPSA10タグで照合）'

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
            ' 12/09 16:00にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10鑑定品19枚を再取得。'
            'アビスアイ6,700→6,800・メガシンフォニア6,800→6,900・MEGAドリームex 10,600→10,700・'
            'メガブレイブ7,100→7,200の4件値上げ（他の27BOXとHEROINES PRECIOUS 12,500は据え置き）。'
            'アビスアイ・メガシンフォニア・MEGAドリームexが単独1位、メガブレイブは買取ひよこと同額の1位タイへ。'
            'PSA10は19枚すべて据え置き。')

N = {
    'id': 'notice-1209-1600-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 16:00：アビスアイ6,800・メガシンフォニア6,900・MEGAドリームex 10,700が単独1位、メガブレイブ7,200はひよこと1位タイ',
    'body': ('ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10鑑定品19枚を全件取り直しました。'
             '値上がりは4件＝アビスアイ 6,700→6,800円、メガシンフォニア 6,800→6,900円、'
             'MEGAドリームex 10,600→10,700円、メガブレイブ 7,100→7,200円。'
             'これでアビスアイ6,800円はブルロケ秋葉原6,700円を抜いて単独1位（前は同額の1位タイ）、'
             'メガシンフォニア6,900円もブルロケ6,800円を抜いて単独1位（前は同額の1位タイ）、'
             'MEGAドリームex 10,700円はトレカラウンジ別館・ブルロケ秋葉原の10,600円を抜いて単独1位（前は3店同額の1位タイ）になりました。'
             'メガブレイブ7,200円は買取ひよこ7,200円と同額の1位タイ（前は2位タイ）。'
             '据え置きはハドウシーカー6,600・30th CELEBRATION 18,000・ストームエメラルダ7,000・'
             'ニンジャスピナー6,500・ムニキスゼロ6,900・インフェルノX 13,000・ブラックボルト19,300・'
             'ホワイトフレア18,000・ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,600・'
             '超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000、'
             'ワンピはOP-18 6,500・EB-05 7,600・OP-17 7,500・OP-16 7,100・EB-04 11,800・EB-03 10,500・'
             'PRB-02 8,600・EB-02 20,100・PRB-01 17,700・EB-01 17,800・OP-05 38,100・OP-01 28,200・'
             'HEROINES PRECIOUS 12,500です。'
             'PSA10は19枚（リーリエ#397 9,000,000・ロイヤルマスク#085 10,000,000・アセロラ#395 2,700,000・'
             'アセロラ#056 1,340,000・リーリエ#119 2,010,000・グズマ#396 270,000・マオ#055 128,000・'
             'スイレン#118 195,000・エリカのおもてなし#190 164,000／#107 38,600・リーリエ#066 1,030,000・'
             'アローラの仲間たち#401 468,000・ルザミーネ#120 360,000／#055 229,000・ルチア#104 216,000・'
             'かんこうきゃく#192 215,000・ピカチュウ(20th)279 4,400,000・マリオピカチュウ#294 4,400,000・'
             'ルイージピカチュウ#296 2,400,000）は全件据え置きでした。'
             '価格は状態S（10万円以上で送料無料・到着日振込・承認時価格保証）で、追跡BOXは全件「減額なし」です。'
             '他店との順位はハナトレに本日取得済みの価格との比較です。'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-09 16:03〜16:05 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件、HEROINES PRECIOUS（未開封OTHER）12,500円を検索で、'
    'PSA10鑑定品は?type=PSA&page=1〜20の鑑定品790件からPSA10タグ×型番一致の19枚を照合。'
    '商品カードの¥表示と埋め込みJSONの状態S価格を全217商品で突合し不一致0件、追跡31BOXは全件「減額なし」を確認。'
    '変動はBOX4件（アビスアイ6,700→6,800・メガシンフォニア6,800→6,900・MEGAドリームex 10,600→10,700・'
    'メガブレイブ7,100→7,200）でPSA10は19枚すべて据え置き／https://shinsoku-tcg.com/yuso-kaitori）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('box changes', len(changes), changes)
print('psa changes', len(psa_changes))
for c in psa_changes:
    print('  ', c)
