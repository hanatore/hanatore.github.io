#!/usr/bin/env python3
"""2026-11-30 PSA10買取比較データを data.json に反映する。

出典（すべて買取表画像を原寸DL→目視照合。推測値なし）
  シンソク @shinsoku_price 11/30(月) ポケカ 減額なしPSA買取情報
    https://x.com/shinsoku_price/status/2127031060366303720 （11/29 22:24 JST投稿・11/30対象）
    画像4枚 = ①サポート表(8列x8行) ②サポート表 ③高額ピカチュウ表 ④高額ピカチュウ表
    画像内スラブのラベルで セット名・カード番号(#397 等)・カード名を1枚ずつ照合。
    条件: 郵送買取でも減額なし／ケース割れ・インクド・日焼けは返却／旧ラベルは対象外。
    ユーザー情報のPSA専用アカウント @shinsoku_psa は11/30時点でX上404（非公開・削除）。
    同一のPSA10買取表は公式買取表アカウント @shinsoku_price の上記投稿で確認できたため、そちらを出典とした。
  リプレイ名古屋大須店 @replay_oosu 11/30 PSA10超強化買取表（7枚・当日のみ有効）
    https://x.com/replay_oosu/status/2127255354816037142
    カード名は札の印刷名を1枚ずつ目視。表に型番の記載はない。
    ※リプレイの価格は「11/30当日のみ有効」の当日買取表。
  PDG Collector's Shop 名古屋駅前店 @PDG_nagoya 11/30 ワンピースPSA10買取表
    https://x.com/PDG_nagoya/status/2127249504512758159
    10列x5行=50枚のうち上位20枚（2,334,000〜25,000）を収録。型番の記載なし。
  買取番長 @KaitoriBancho 11/30 ポケカPSA保証
    https://x.com/KaitoriBancho/status/2127267748011253942
    PSA10(AR/CHR) ¥4,000保証・PSA9(AR/CHR) ¥2,000保証／画像更新日 2026.11.16
    同一カードお一人5枚まで・状態により減額。

同一カードが複数店の表にあるものは1アイテムにまとめ、offers に店ごとの価格を入れて
店舗差（価格差バンナー）が出るようにしている。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

ASOF = '2026-11-30'
SK = 'https://x.com/shinsoku_price/status/2127031060366303720'
RP = 'https://x.com/replay_oosu/status/2127255354816037142'
PDG = 'https://x.com/PDG_nagoya/status/2127249504512758159'

SK_NOTE = 'シンソク 11/30 PSA10買取表（減額なし・郵送可）'
RP_NOTE = 'リプレイ大須 11/30 PSA10超強化買取表（当日のみ有効）'
PDG_NOTE = 'PDG名駅 11/30 ワンピPSA10買取表'


def off(store, price, url, note, asof=ASOF):
    return {'storeId': store, 'type': 'buy', 'price': price, 'asOf': asof,
            'source': 'actual', 'sourceUrl': url, 'note': note}


def item(iid, game, name, code, sets, img, offers, note=''):
    return {'id': iid, 'game': game, 'name': name, 'code': code, 'set': sets,
            'grade': 'PSA10', 'image': img, 'offers': offers, 'note': note}


items = []

# ---------- シンソクのみ（サポート表） ----------
sk_only = [
    ('psa-sk-lillie-397', 'リーリエ', '#397', 'SM PROMO / Extra Battle Day', 'sk-00.jpg', 9100000),
    ('psa-sk-royalmask-085', 'ロイヤルマスク', '#085', 'SM PROMO / Shining Legends', 'sk-01.jpg', 10000000),
    ('psa-sk-acerola-395', 'アセロラ', '#395', 'SM PROMO / Extra Battle Day', 'sk-02.jpg', 2790000),
    ('psa-sk-acerola-056', 'アセロラ', '#056', 'SUN & MOON / S.E.P. Facing a New Trial', 'sk-03.jpg', 1410000),
    ('psa-sk-lillie-119', 'リーリエ', '#119', 'SUN & MOON / GX Battle Boost', 'sk-04.jpg', 1940000),
    ('psa-sk-guzma-396', 'グズマ', '#396', 'SM PROMO / Extra Battle Day', 'sk-07.jpg', 310000),
    ('psa-sk-mallow-055', 'マオ', '#055', 'SUN & MOON / Alolan Moonlight', 'sk-11.jpg', 144000),
    ('psa-sk-lana-118', 'スイレン', '#118', 'SUN & MOON / GX Battle Boost', 'sk-12.jpg', 185000),
    ('psa-sk-erika-190', 'エリカのおもてなし', '#190', 'SUN & MOON / Tag Team GX All Stars', 'sk-14.jpg', 158000),
    ('psa-sk-erika-107', 'エリカのおもてなし', '#107', 'SUN & MOON / Tag Bolt', 'sk-15.jpg', 47700),
]
for iid, name, code, sets, img, price in sk_only:
    items.append(item(iid, 'pokeca', name, code, sets, './assets/psa/' + img,
                      [off('shinsoku', price, SK, SK_NOTE)], '札のラベル（セット名・番号）まで照合'))

# ---------- リプレイ + シンソク 両方にあるカード（店舗差が出る） ----------
both = [
    ('psa-lillie-moon', 'リーリエ', '#066', 'SUN & MOON / Collection Moon', 'rp1-02.jpg', 1050000, 1150000),
    ('psa-alola-friends', 'アローラの仲間たち', '#401', 'SM PROMO / Lmt.Ed.Coll. Master Battle Set', 'rp1-04.jpg', 510000, 550000),
    ('psa-lusamine-120', 'ルザミーネ', '#120', 'SUN & MOON / GX Battle Boost', 'rp1-06.jpg', 382000, 410000),
    ('psa-lusamine-055', 'ルザミーネ', '#055', 'SUN & MOON / Ultradimensional Beasts', 'rp1-09.jpg', 230000, 245000),
    ('psa-lisia-104', 'ルチア', '#104', 'SUN & MOON / Sky-Splitting Charisma', 'rp1-07.jpg', 227000, 240000),
    ('psa-sightseer-192', 'かんこうきゃく', '#192', 'SUN & MOON / Tag Team GX All Stars', 'rp1-08.jpg', 210000, 230000),
    ('psa-pikachu-279', 'ピカチュウ（20th Anniversary）', '#279', 'XY PROMO / 20th Anniversary Festa', 'rp4-00.jpg', 4600000, 4000000),
    ('psa-mario-pikachu-294', 'マリオピカチュウ', '#294', 'XY PROMO / Mario Pikachu Special Box', 'rp4-01.jpg', 4810000, 5100000),
    ('psa-luigi-pikachu-296', 'ルイージピカチュウ', '#296', 'XY PROMO / Luigi Pikachu Special Box', 'rp4-02.jpg', 2540000, 2720000),
]
for iid, name, code, sets, img, skp, rpp in both:
    items.append(item(iid, 'pokeca', name, code, sets, './assets/psa/' + img,
                      [off('shinsoku', skp, SK, SK_NOTE), off('replay', rpp, RP, RP_NOTE)],
                      'シンソクは札のラベル、リプレイは札の印刷名で同一絵柄を確認'))

# ---------- リプレイのみ ----------
rp_only = [
    ('psa-rp-lillie-a', 'リーリエ', 'rp1-00.jpg', 2150000),
    ('psa-rp-acerola', 'アセロラ', 'rp1-01.jpg', 1530000),
    ('psa-rp-occultmania', 'オカルトマニア', 'rp1-03.jpg', 670000),
    ('psa-rp-sana', 'サナ', 'rp1-05.jpg', 400000),
    ('psa-rp-vaporeon', 'シャワーズVMAX', 'rp2-00.jpg', 970000),
    ('psa-rp-jolteon', 'サンダースVMAX', 'rp2-01.jpg', 950000),
    ('psa-rp-flareon', 'ブースターVMAX', 'rp2-02.jpg', 720000),
    ('psa-rp-rayquaza-vmax', 'レックウザVMAX', 'rp2-03.jpg', 920000),
    ('psa-rp-umbreon-vmax', 'ブラッキーVMAX', 'rp2-04.jpg', 710000),
    ('psa-rp-gengar-vmax', 'ゲンガーVMAX', 'rp2-05.jpg', 354000),
    ('psa-rp-sylveon-vmax', 'ニンフィアVMAX', 'rp2-06.jpg', 183000),
    ('psa-rp-glaceon', 'グレイシアVMAX', 'rp2-07.jpg', 113000),
    ('psa-rp-leafeon', 'リーフィアVMAX', 'rp2-08.jpg', 95000),
    ('psa-rp-espeon', 'エーフィVMAX', 'rp2-09.jpg', 55000),
    ('psa-rp-latias', 'ラティアス&ラティオスGX', 'rp3-00.jpg', 930000),
    ('psa-rp-pikachu-zekrom-a', 'ピカチュウ&ゼクロムGX', 'rp3-01.jpg', 650000),
    ('psa-rp-gengar-mimikyu', 'ゲンガー&ミミッキュGX', 'rp3-02.jpg', 505000),
    ('psa-rp-mewtwo-mew', 'ミュウツー&ミュウGX', 'rp3-03.jpg', 415000),
    ('psa-rp-pikachu-zekrom-b', 'ピカチュウ&ゼクロムGX（レインボー）', 'rp3-04.jpg', 475000),
    ('psa-rp-reshiram-charizard', 'レシラム&リザードンGX', 'rp3-05.jpg', 280000),
    ('psa-rp-umbreon-darkrai', 'ブラッキー&ダークライGX', 'rp3-06.jpg', 255000),
    ('psa-rp-gardevoir-sylveon', 'サーナイト&ニンフィアGX', 'rp3-07.jpg', 230000),
    ('psa-rp-magikarp-wailord', 'コイキング&ホエルオーGX', 'rp3-08.jpg', 305000),
    ('psa-rp-arceus-trio', 'アルセウス&ディアルガ&パルキアGX', 'rp3-09.jpg', 190000),
    ('psa-rp-poncho-greninja', 'ポンチョを着たピカチュウ（ゲッコウガ）', 'rp4-03.jpg', 3270000),
    ('psa-rp-poncho-charizard', 'ポンチョを着たピカチュウ（リザードン）', 'rp4-04.jpg', 2610000),
    ('psa-rp-poncho-tyranitar', 'ポンチョを着たピカチュウ（バンギラス）', 'rp4-05.jpg', 2580000),
    ('psa-rp-poncho-rayquaza', 'ポンチョを着たピカチュウ（レックウザ）', 'rp4-06.jpg', 2280000),
    ('psa-rp-poncho-magikarp', 'コイキングのポンチョを着たピカチュウ', 'rp4-07.jpg', 1950000),
    ('psa-rp-gyarados-pikachu', 'ギャラドスごっこピカチュウ', 'rp4-08.jpg', 1920000),
    ('psa-rp-skull-pikachu', 'スカル団ごっこピカチュウ', 'rp4-09.jpg', 2200000),
    ('psa-rp-charizard-vmax', 'リザードンVMAX', 'rp5-00.jpg', 1700000),
    ('psa-rp-charizard-v', 'リザードンV', 'rp5-01.jpg', 1030000),
    ('psa-rp-charizard-gx', 'リザードンGX', 'rp5-02.jpg', 910000),
    ('psa-rp-mewtwo-gx-a', 'ミュウツーGX', 'rp5-03.jpg', 620000),
    ('psa-rp-mewtwo-gx-b', 'ミュウツーGX（別絵柄）', 'rp5-04.jpg', 440000),
    ('psa-rp-gengar-gx', 'ゲンガーGX', 'rp5-05.jpg', 1250000),
    ('psa-rp-mega-charizard', 'メガリザードンEX', 'rp5-06.jpg', 850000),
    ('psa-rp-mega-lucario', 'メガルカリオEX', 'rp5-07.jpg', 326000),
    ('psa-rp-mega-gardevoir', 'メガサーナイトEX', 'rp5-08.jpg', 115000),
    ('psa-rp-mega-venusaur', 'メガフシギバナEX', 'rp5-09.jpg', 103000),
]
for iid, name, img, price in rp_only:
    items.append(item(iid, 'pokeca', name, '', 'リプレイ大須 PSA10表（型番記載なし）',
                      './assets/psa/' + img, [off('replay', price, RP, RP_NOTE)],
                      '札の印刷名で照合（表に型番なし）'))

# ---------- PDG名駅 ワンピース PSA10 ----------
pdg_rows = [
    ('モンキー・D・ルフィ', 2334000), ('ポートガス・D・エース', 877000),
    ('マーシャル・D・ティーチ', 271000), ('しらほし', 261000),
    ('ボア・ハンコック', 248000), ('ウソップ', 213000),
    ('シャーロット・プリン', 212000), ('ボルサリーノ', 194000),
    ('ジュラキュール・ミホーク', 164000), ('トラファルガー・ロー', 121000),
    ('モンキー・D・ルフィ（別絵柄）', 120000), ('コビー', 87000),
    ('シャーロット・プリン（別絵柄）', 73000), ('Sanji', 57000),
    ('ロロノア・ゾロ', 46000), ('ナミ', 40000),
    ('シャーロット・リンリン', 34000), ('コビー（別絵柄）', 32000),
    ('ジュエリー・ボニー', 26000), ('ポートガス・D・エース（別絵柄）', 25000),
]
for i, (name, price) in enumerate(pdg_rows):
    items.append(item(f'psa-pdg-{i:02d}', 'onepiece', name, '',
                      'PDG名駅 ワンピPSA10表（型番記載なし）', f'./assets/psa/pdg-{i:02d}.jpg',
                      [off('pdg', price, PDG, PDG_NOTE)], '札の印刷名で照合（表に型番なし）'))

d['psaCards'] = items

# ---------- 店舗の注記 ----------
for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = ASOF
        s['note'] = ('名古屋に店舗なし。全国から郵送買取（10万円以上で送料無料・到着日振込・承認時価格保証）、店頭は関東12店。'
                     'X @shinsoku_price がポケカ/ワンピ/遊戯王/WS/DBの未開封BOX買取表を毎日投稿。'
                     '11/30のBOX表は画像掲載分すべて「無制限×減額なし」（シュリンク破れ・箱潰れも同額、過度な潰れ・シュリンクカット・日焼けは返却/減額）。'
                     'PSA10は@shinsoku_priceの11/30「減額なしPSA買取情報」でサポート・高額ピカチュウの表を公開（郵送でも減額なし、ケース割れ・インクド・日焼けは返却、旧ラベルは対象外）。'
                     'PSA専用アカウント@shinsoku_psaの投稿は11/30時点でX上404（非公開/削除）のため、同内容を公式買取表アカウントで確認。')
    elif s['id'] == 'replay':
        s['lastChecked'] = ASOF
        s['note'] = ('店頭買取。買取受付は当日のX告知どおり（11/30は13:30〜・当日のみ有効）。'
                     '11/30の買取表はPSA10鑑定品の「超強化買取表」7枚のみで、未開封BOX・未鑑定シングルの価格表は公開されていない。'
                     'PSA10は1枚から高額買取、状態・相場・在庫で変動、ダメージ大は買取不可。'
                     '11/30のPSA10表70枚のうち、名古屋の店頭で扱う主要50枚（サポート・ブイズVMAX・TAG TEAM・ポンチョピカチュウ・リザードン系）を収録。')
    elif s['id'] == 'pdg':
        s['lastChecked'] = ASOF
        s['note'] = ('PSA鑑定品とシングル中心の買取（旧裏・カードeも買取）。'
                     '11/30はPSA10のワンピース表（50枚）と遊戯王表を公開。ポケカBOX・未鑑定シングルの表はこの日の投稿からは確認できず価格は未収録。'
                     'ワンピPSA10表は上位20枚（2,334,000〜25,000）を収録。買取表に載っていない商品は買取対象外、枚数限定。販売品の全国郵送対応あり（送料別）。')
    elif s['id'] == 'koduckya':
        s['note'] = ('4Fが販売フロア（ビルは4F・5F）。Xで「減額なしBOX買取表」とPSA10買取表を毎日更新。'
                     'ハドウシーカー¥6,800・151¥47,000は11/29 16:06に受付終了。旧裏BOXは別枠の高額買取表（最高¥24,000,000）。'
                     '11/29のPSA表はピカチュウのプロモ約96枚のみで、札に型番がなく同一名の別絵柄が多いためPSA10比較には収録していない（BOXとシングルのみ）。'
                     '郵送買取・郵送販売はLINE（@590jdk…）で受付、BOX表の郵送は対象外の回あり。')
    elif s['id'] == 'bancho':
        s['lastChecked'] = ASOF
        s['note'] = ('持ち込みのみ・現金買取（振込希望は当日入金対応）。BOX買取価格をXで日次更新、規定数で価格変更。店舗前に駐車場2台。'
                     '再シュリンク品は通報対象。11/30投稿：AR/CHR保証¥180（MEGAシリーズ除く・同一カード30枚まで）、'
                     'PSA10（AR/CHR）¥4,000保証／PSA9（AR/CHR）¥2,000保証（画像更新日2026.11.16・同一カードお一人5枚まで・状態により減額）。')

# ---------- 最低保証（PSA） ----------
psa_guarantees = [
    {'storeId': 'bancho', 'game': 'pokeca', 'label': 'PSA10 鑑定品（AR・CHRのみ）', 'amount': 4000,
     'conditions': ['AR・CHRのPSA10が対象', '同一カードはお一人5枚まで', '状態により減額の場合あり',
                    '画像の更新日は2026.11.16', '規定数集まり次第終了'],
     'note': 'PSA保証（11/30投稿）', 'asOf': ASOF, 'source': 'actual',
     'sourceUrl': 'https://x.com/KaitoriBancho/status/2127267748011253942'},
    {'storeId': 'bancho', 'game': 'pokeca', 'label': 'PSA9 鑑定品（AR・CHRのみ）', 'amount': 2000,
     'conditions': ['AR・CHRのPSA9が対象', '同一カードはお一人5枚まで', '状態により減額の場合あり',
                    '画像の更新日は2026.11.16', '規定数集まり次第終了'],
     'note': 'PSA保証（11/30投稿）', 'asOf': ASOF, 'source': 'actual',
     'sourceUrl': 'https://x.com/KaitoriBancho/status/2127267748011253942'},
]
d['guarantees'] = psa_guarantees + d['guarantees']

# ---------- meta ----------
d['meta']['version'] = '0.6.0'
d['meta']['updatedAt'] = '2026-11-30T16:40:00+09:00'
d['meta']['disclaimer'] = ('個人用プロトタイプです。掲載価格は2026-11-27〜30に店舗X・各店サイト・集計サイト・お宝創庫グループPOSで確認した実データのみを収録しています（未確認店舗は空欄）。'
                           'PSA10は鑑定品の買取価格で、ケース割れ・インクド・日焼け・旧ラベルなどで減額・返却になることがあります。売る前に必ず各店の最新買取表と店頭査定を確認してください。')
d['meta']['sources'] = [
    'シンソク X @shinsoku_price 11/30 減額なしPSA買取情報（ポケカPSA10 サポート表・高額ピカチュウ表／https://x.com/shinsoku_price/status/2127031060366303720）',
    'PSA専用アカウント @shinsoku_psa（11/30時点でX上404のため、同内容を @shinsoku_price の上記投稿で確認）',
    'リプレイ名古屋大須店 X @replay_oosu 11/30 PSA10超強化買取表7枚（当日のみ有効・受付13:30〜／https://x.com/replay_oosu/status/2127255354816037142）',
    "PDG Collector's Shop 名古屋駅前店 X @PDG_nagoya 11/30 ワンピースPSA10買取表（https://x.com/PDG_nagoya/status/2127249504512758159）",
    '買取番長 X @KaitoriBancho 11/30 ポケカPSA保証（PSA10 AR/CHR ¥4,000・PSA9 ¥2,000／https://x.com/KaitoriBancho/status/2127267748011253942）',
] + d['meta']['sources']

notices = [
    {'date': '2026-11-30', 'shop': 'PSA10買取比較', 'game': 'pokeca', 'storeId': '',
     'title': 'PSA10買取比較を追加しました💎',
     'body': 'シンソク・リプレイ大須・PDG名駅の11/30買取表からPSA10の実価格を収録。'
             '検索タブの「PSA10」とホームの「PSA10 買取ランキング」で比べられます。同じカードは店舗差も表示します。'},
    {'date': '2026-11-30', 'shop': 'PSA10買取比較', 'game': 'onepiece', 'storeId': '',
     'title': 'ワンピPSA10（PDG名駅）を追加しました💎',
     'body': 'PDG名駅の11/30ワンピPSA10表から上位20枚を収録（モンキー・D・ルフィ ¥2,334,000 ほか）。'},
]
d['meta']['notices'] = notices + d['meta']['notices']

P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print('psa cards:', len(items), 'guarantees:', len(d['guarantees']))
for g in ('pokeca', 'onepiece'):
    print(g, len([i for i in items if i['game'] == g]))
