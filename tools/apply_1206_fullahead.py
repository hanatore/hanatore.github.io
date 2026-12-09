#!/usr/bin/env python3
"""2026-12-06 郵送買取「フルアヘッド」を追加し、BOXを発売日の新しい順に並べ替える。

フルアヘッド（fullahead-buy.com）
  買取表: https://fullahead-buy.com/?shopbrand=pk&subcat=33 （ポケモンカード）
  商品API（fetchRecords.php app=38）から 11,123件（ポケカ）を取得し、
  data.json の boxes 18種は「未開封BOX・パック」カテゴリの pokebox-* と商品名で、
  cards 51枚は PRODUCT_NAME の型番（PK-<型番>-<番号>）＋レアリティで完全一致させて価格を収録。
  ガイド: https://fullahead-buy.com/bulk/
    郵送先 〒466-0064 愛知県名古屋市昭和区鶴舞2-2-7（株）フルアヘッド 買取査定担当・TEL 052-870-1275
    到着当日中に査定／18:00までの買取了承で翌営業日午前入金／振込手数料168円差引
    査定3万円以上で送料+500円・7万円以上で+1,000円／返送はゆうパケットのみ店負担
  ワンピース（https://fullahead-buy.com/shopbrand/no-opc/）はカテゴリが
    ブースター/エクストラブースター/プレミアムブースター/スタートデッキ/プロモーション/未開封商品/その他
    のみで、未開封BOXの買取掲載がないため価格は収録しない（推測値は入れない）。

買取ひよこ 12/06 15:47 更新（30th CELEBRATION）
  https://x.com/kaitorihiyoko/status/2129467799705940134

BOX発売日は公式で確認して release を揃え、ポケカ・ワンピそれぞれ発売日の新しい順に並べる。
  ポケカ: https://www.pokemon-card.com/products/index.html?productType=expansion
  ワンピ: https://www.onepiece-cardgame.com/products/
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
ASOF = '2026-12-06'
PK_URL = 'https://fullahead-buy.com/?shopbrand=pk&subcat=33'
OP_URL = 'https://fullahead-buy.com/shopbrand/no-opc/'
GUIDE_URL = 'https://fullahead-buy.com/bulk/'

# --- 店舗 ---
store = {
    'id': 'fullahead',
    'name': 'フルアヘッド（郵送買取）',
    'short': 'フルアヘッド',
    'area': '郵送（全国）／愛知県名古屋市（本社は昭和区鶴舞・店頭は大須1号店）',
    'address': '〒466-0064 愛知県名古屋市昭和区鶴舞2-2-7（株）フルアヘッド 買取査定担当（郵送先）',
    'hours': '郵送買取はWebのまとめて査定フォームで受付／査定は商品到着当日中（連絡が夜間になる場合あり）',
    'tel': '052-870-1275',
    'x': 'fullahead_osu',
    'games': ['pokeca'],
    'lastChecked': ASOF,
    'note': ('郵送買取（Webフォーム申込→発送→査定）。到着当日中に査定し、18:00までの買取了承で翌営業日午前までに入金確認できるよう手配。'
             '振込は銀行口座または郵便口座で、振込名義は カ)フルアヘッド、振込手数料168円を査定金額から差し引く。'
             '査定3万円以上で送料+500円・7万円以上で+1,000円、返送はゆうパケットのみ店負担。'
             '申込後にマイページが発行され、買取りIDを送り状の依頼主欄に併記する。身分証が必要（未成年は親権者同意＋親権者身分証）。'
             'ポケカは未開封BOXとシングルを買取表に掲載。ワンピースカードゲームの買取表はシングルのみで未開封BOXの掲載がないため、ワンピBOXの価格は未収録。'
             'Xリンクはフルアヘッド大須1号店（@fullahead_osu）のアカウント。'),
    'sourceType': 'actual',
    'methods': ['郵送買取'],
    'areaKey': '郵送',
    'xBuy': 'fullahead_osu',
    'buybackUrl': PK_URL,
}
if not any(s['id'] == 'fullahead' for s in d['stores']):
    d['stores'].append(store)

# --- ポケカ未開封BOX（box_id: (商品コード, 価格)）---
fa_boxes = {
    'hadou': ('pokebox-m01-010', 6000),
    '30th': ('pokebox-m01-009', 15000),
    'megabrave': ('pokebox-m01-001', 6000),
    'infernox': ('pokebox-m01-003', 14500),
    'terastal': ('pokebox-sv01-020', 14000),
    'f151': ('pokebox-sv01-006', 38000),
    'supervolt': ('pokebox-sv01-019', 24000),
    'paradise': ('pokebox-sv01-018', 14000),
    'blackbolt': ('pokebox-sv01-024', 22000),
    'whiteflare': ('pokebox-sv01-025', 19000),
    'rocket': ('pokebox-sv01-023', 19000),
    'heatwave': ('pokebox-sv01-022', 16000),
    'munikis': ('pokebox-m01-005', 8000),
    'ninjaspinner': ('pokebox-m01-006', 7000),
    'abysseye': ('pokebox-m01-007', 6300),
    'stormemerald': ('pokebox-m01-008', 6000),
    'megasymphonia': ('pokebox-m01-002', 6000),
    'megadream': ('pokebox-m01-004', 10000),
}

# --- 主要シングル（card_id: (価格, 買取表の商品名, カテゴリ)）---
fa_cards = {
    'kihada-sar': (4800, 'PK-SV1a-099 キハダ SAR', '[SV1a] 強化拡張パック トリプレットビート'),
    'nanjamo-sar': (3800, 'PK-SV4a-350 ナンジャモ SAR', '[SV4a] ハイクラスパック シャイニートレジャーex'),
    'erika-sar': (3000, 'PK-SV2a-206 エリカの招待 SAR', '[SV2a] 強化拡張パック ポケモンカード151'),
    'mimikyu-csr': (5600, 'PK-S8b-234 ミミッキュVMAX CSR', '[S8b] ハイクラスパック VMAXクライマックス'),
    'baxcalibur-csr': (1500, 'PK-S8b-216 バシャーモV CSR', '[S8b] ハイクラスパック VMAXクライマックス'),
    'matsuba-sar': (4200, 'PK-SV5K-097 マツバの確信 SAR', '[SV5K] 拡張パック ワイルドフォース'),
    'mega-diancie-sar': (1000, 'PK-M2a-238 メガディアンシーex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'zeiyu-sar': (11000, 'PK-SV6-130 ゼイユ SAR', '[SV6] 拡張パック 変幻の仮面'),
    'mega-charizard-x-mur': (80000, 'PK-M2-116 メガリザードンXex MUR', '[M2] インフェルノX'),
    'mega-charizard-y-mur': (200000, 'PK-MC-766 メガリザードンYex【MUR仕様】', '[MC] スタートデッキ100 バトルコレクション'),
    'pikachu-ex-sar': (60000, 'PK-MC-764 ピカチュウex【SAR仕様】', '[MC] スタートデッキ100 バトルコレクション'),
    'mega-charizard-x-sar': (48000, 'PK-M2-110 メガリザードンXex SAR', '[M2] インフェルノX'),
    'mega-lucario-mur': (42000, 'PK-M7-114 メガルカリオZex MUR', '[M7] ハドウシーカー'),
    'mega-lucario-sar': (9000, 'PK-M7-110 メガルカリオZex SAR', '[M7] ハドウシーカー'),
    'mega-absol-sar': (4300, 'PK-M7-108 メガアブソルZex SAR', '[M7] ハドウシーカー'),
    'mega-garchomp-sar': (3800, 'PK-M7-111 メガガブリアスZex SAR', '[M7] ハドウシーカー'),
    'koruni-sar': (2400, 'PK-M7-112 コルニの本気 SAR', '[M7] ハドウシーカー'),
    'maxi-sar': (1900, 'PK-M7-113 マキシの熱血 SAR', '[M7] ハドウシーカー'),
    'symbola-sar': (600, 'PK-M7-109 シンボラーex SAR', '[M7] ハドウシーカー'),
    'mega-lucario-sr': (1300, 'PK-M7-096 メガルカリオZex SR', '[M7] ハドウシーカー'),
    'telepath-energy-sr': (450, 'PK-M7-105 テレパス超エネルギー SR', '[M7] ハドウシーカー'),
    'koruni-sr': (600, 'PK-M7-101 コルニの本気 SR', '[M7] ハドウシーカー'),
    'mega-absol-sr': (700, 'PK-M7-093 メガアブソルZex SR', '[M7] ハドウシーカー'),
    'mega-garchomp-sr': (450, 'PK-M7-098 メガガブリアスZex SR', '[M7] ハドウシーカー'),
    'blastoise-ar': (800, 'PK-M7-081 カメックス AR', '[M7] ハドウシーカー'),
    'ninetales-ar': (200, 'PK-M7-080 キュウコン AR', '[M7] ハドウシーカー'),
    'riolu-ar': (200, 'PK-M7-085 リオル AR', '[M7] ハドウシーカー'),
    'regigigas-ar': (100, 'PK-M7-090 レジギガス AR', '[M7] ハドウシーカー'),
    'm7-lucario-rr': (400, 'PK-M7-057 メガルカリオZex RR', '[M7] ハドウシーカー'),
    'm6-rayquaza-mur': (48000, 'PK-M6-113 メガレックウザex MUR', '[M6] ストームエメラルダ'),
    'm6-rayquaza-sar': (20000, 'PK-M6-110 メガレックウザex SAR', '[M6] ストームエメラルダ'),
    'm6-raikou-sar': (2000, 'PK-M6-108 ライコウex SAR', '[M6] ストームエメラルダ'),
    'm6-higana-sar': (900, 'PK-M6-112 ヒガナの信頼 SAR', '[M6] ストームエメラルダ'),
    'm5-darkrai-mur': (18000, 'PK-M5-118 メガダークライex MUR', '[M5] アビスアイ'),
    'm5-darkrai-sar': (6000, 'PK-M5-114 メガダークライex SAR', '[M5] アビスアイ'),
    'm5-muku-sar': (1500, 'PK-M5-117 ムク SAR', '[M5] アビスアイ'),
    'm5-morpeko-sar': (1500, 'PK-M5-115 モルペコex SAR', '[M5] アビスアイ'),
    'm5-zeraora-sar': (900, 'PK-M5-112 メガゼラオラex SAR', '[M5] アビスアイ'),
    'm5-chandelier-sar': (900, 'PK-M5-113 メガシャンデラex SAR', '[M5] アビスアイ'),
    'm2a-gengar-sar': (20000, 'PK-M2a-240 メガゲンガーex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-pikachu-sar': (13000, 'PK-M2a-234 ピカチュウex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-dragonite-mur': (14000, 'PK-M2a-250 メガカイリューex MUR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-dragonite-sar': (11000, 'PK-M2a-246 メガカイリューex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-rocket-mewtwo-sar': (6000, 'PK-M2a-237 ロケット団のミュウツーex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-zoroark-sar': (3800, 'PK-M2a-242 Nのゾロアークex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm2a-harabarie-sar': (1500, 'PK-M2a-236 ナンジャモのハラバリーex SAR', '[M2a] ハイクラスパック MEGAドリームex'),
    'm1l-lucario-mur': (28000, 'PK-M1L-092 メガルカリオex MUR', '[M1L] メガブレイブ'),
    'm1l-lillie-sar': (9000, 'PK-M1L-091 リーリエの決心 SAR', '[M1L] メガブレイブ'),
    'm1s-gardevoir-mur': (20000, 'PK-M1S-092 メガサーナイトex MUR', '[M1S] メガシンフォニア'),
    'm1s-gardevoir-sar': (5000, 'PK-M1S-087 メガサーナイトex SAR', '[M1S] メガシンフォニア'),
    'm6a-lugia': (14000, 'PK-M6a-142 ルギア', '[M6a] 30th CELEBRATION'),
}

boxes = {b['id']: b for b in d['boxes']}
cards = {c['id']: c for c in d['cards']}

n_box = 0
for bid, (code, price) in fa_boxes.items():
    b = boxes[bid]
    b['offers'] = [o for o in b.get('offers', []) if not (o['storeId'] == 'fullahead' and o.get('type') == 'buy')]
    b['offers'].append({
        'storeId': 'fullahead', 'type': 'buy', 'cond': 'sealed', 'price': price,
        'asOf': ASOF, 'source': 'actual', 'sourceUrl': PK_URL,
        'note': f'フルアヘッド公式 買取価格表（未開封BOX・パック・{code}／2026-12-06取得・商品名で照合・シュリンク有無の区分なしの1価格）',
    })
    n_box += 1

n_card = 0
for cid, (price, name, cat) in fa_cards.items():
    c = cards[cid]
    c['offers'] = [o for o in c.get('offers', []) if not (o['storeId'] == 'fullahead' and o.get('type') == 'buy')]
    c['offers'].append({
        'storeId': 'fullahead', 'type': 'buy', 'price': price,
        'asOf': ASOF, 'source': 'actual', 'sourceUrl': PK_URL,
        'note': f'フルアヘッド公式 買取価格表（{cat}・型番/レアリティ一致：{name}／2026-12-06取得）',
    })
    n_card += 1
print('fullahead boxes:', n_box, 'cards:', n_card)

# --- 買取ひよこ 12/06 15:47 30th CELEBRATION ---
HIYOKO_1206 = 'https://x.com/kaitorihiyoko/status/2129467799705940134'
b30 = boxes['30th']
b30['offers'] = [o for o in b30['offers'] if not (o['storeId'] == 'hiyoko' and o.get('type') == 'buy')]
for cond, price in (('sealed', 17700), ('opened', 16300)):
    b30['offers'].append({
        'storeId': 'hiyoko', 'type': 'buy', 'cond': cond, 'price': price,
        'asOf': ASOF, 'source': 'actual', 'sourceUrl': HIYOKO_1206,
        'note': '買取ひよこ 12/06 本日の買取強化品（15:47投稿／1パック300円・10パック〜）',
    })

# --- BOXの発売日（公式確認）と並べ替え ---
release = {
    # ポケカ（pokemon-card.com 商品情報・拡張パックの販売日）
    'hadou': '2026-11-27', '30th': '2026-09-16', 'stormemerald': '2026-07-31', 'abysseye': '2026-05-22',
    'ninjaspinner': '2026-03-13', 'munikis': '2026-01-23', 'megadream': '2025-11-28', 'infernox': '2025-09-26',
    'megabrave': '2025-08-01', 'megasymphonia': '2025-08-01', 'blackbolt': '2025-06-06', 'whiteflare': '2025-06-06',
    'rocket': '2025-04-18', 'heatwave': '2025-03-14', 'terastal': '2024-12-06', 'supervolt': '2024-10-18',
    'paradise': '2024-09-13', 'f151': '2023-06-16',
    # ワンピース（onepiece-cardgame.com PRODUCTS 発売日）
    'op18': '2026-11-21', 'eb05': '2026-10-31', 'heroinesprecious': '2026-10-31', 'op17': '2026-08-22',
    'op16': '2026-05-30', 'eb04': '2026-01-31', 'eb03': '2025-10-25', 'prb02': '2025-07-26',
    'eb02': '2025-01-25', 'prb01': '2024-07-27', 'eb01': '2024-01-27', 'op05': '2023-08-26', 'op01': '2022-07-22',
}
missing = [b['id'] for b in d['boxes'] if b['id'] not in release]
assert not missing, missing
for b in d['boxes']:
    b['release'] = release[b['id']]

game_order = {'pokeca': 0, 'onepiece': 1}
d['boxes'].sort(key=lambda b: (game_order[b['game']], [-int(x) for x in b['release'].split('-')]))
for ls in d['latestSets'].values():
    for item in ls:
        item['release'] = release.get(item['boxId'], item['release'])

# --- meta ---
m = d['meta']
m['version'] = '0.9.0'
m['updatedAt'] = '2026-12-06T16:20:00+09:00'
src = m.setdefault('sources', [])
add_src = [
    ('フルアヘッド公式 買取価格表 ポケカ（2026-12-06取得・商品APIの11,123件から「未開封BOX・パック」18種とシングル51枚を商品名の型番＋レアリティで完全一致照合／'
     f'{PK_URL}）'),
    ('フルアヘッド まとめて査定・ご利用ガイド（郵送先 〒466-0064 愛知県名古屋市昭和区鶴舞2-2-7・TEL 052-870-1275／到着当日中に査定・18:00までの買取了承で翌営業日午前入金・'
     f'振込手数料168円・査定3万円以上で送料+500円/7万円以上+1,000円／{GUIDE_URL}）'),
    ('フルアヘッド ワンピースカードゲーム買取表（2026-12-06確認・カテゴリはブースター/エクストラブースター/プレミアムブースター/スタートデッキ/プロモーション/未開封商品/その他のみで、'
     f'未開封BOXの買取掲載なし→ワンピBOXの価格は未収録／{OP_URL}）'),
    ('買取ひよこ X @kaitorihiyoko 12/06 15:47 本日の買取強化品（30th CELEBRATION シュリンク有17,700／無16,300・1パック300円・10パック〜／'
     f'{HIYOKO_1206}）'),
    ('ポケモンカード公式 商品情報 拡張パックの販売日（ハドウシーカー2026-11-27・30th CELEBRATION 2026-09-16・ストームエメラルダ2026-07-31・アビスアイ2026-05-22・'
     'ニンジャスピナー2026-03-13・ムニキスゼロ2026-01-23・MEGAドリームex2025-11-28・インフェルノX2025-09-26・メガブレイブ/メガシンフォニア2025-08-01・'
     'ブラックボルト/ホワイトフレア2025-06-06・ロケット団の栄光2025-04-18・熱風のアリーナ2025-03-14・テラスタルフェスex2024-12-06・超電ブレイカー2024-10-18・'
     '楽園ドラゴーナ2024-09-13・ポケモンカード151 2023-06-16／https://www.pokemon-card.com/products/index.html?productType=expansion）'),
    ('ONE PIECEカードゲーム公式 PRODUCTS 発売日（OP-18 2026-11-21・EB-05/HEROINES PRECIOUS BOX 2026-10-31・OP-17 2026-08-22・OP-16 2026-05-30・'
     'EB-04 2026-01-31・EB-03 2025-10-25・PRB-02 2025-07-26・EB-02 2025-01-25・PRB-01 2024-07-27・EB-01 2024-01-27・OP-05 2023-08-26・OP-01 2022-07-22／'
     'https://www.onepiece-cardgame.com/products/）'),
]
for line in add_src:
    if line not in src:
        src.append(line)
m['sources'] = src

notices = m.setdefault('notices', [])
new_notices = [
    {
        'date': ASOF, 'shop': 'フルアヘッド（郵送買取）', 'storeId': 'fullahead', 'game': 'pokeca',
        'title': '郵送買取のフルアヘッドを追加（ポケカ未開封BOX18種・シングル51枚）',
        'body': ('愛知県名古屋市の郵送買取。到着当日中に査定し、18:00までの買取了承で翌営業日午前に入金確認、振込手数料は168円。'
                 '査定3万円以上で送料+500円・7万円以上で+1,000円。BOXはハドウシーカー6,000・30th15,000・ストームエメラルダ6,000・'
                 'アビスアイ6,300・ニンジャスピナー7,000・ムニキスゼロ8,000・MEGAドリームex10,000・インフェルノX14,500・メガブレイブ/メガシンフォニア6,000・'
                 'ブラックボルト22,000・ホワイトフレア19,000・ロケット団19,000・熱風16,000・151 38,000・超電ブレイカー24,000・テラスタルフェス14,000・楽園ドラゴーナ14,000。'
                 'BOXはシュリンク有無の区分がない1価格です。'),
    },
    {
        'date': ASOF, 'shop': 'フルアヘッド（郵送買取）', 'storeId': 'fullahead', 'game': 'pokeca',
        'title': 'フルアヘッドのシングル51枚を追加（メガリザードンY MUR 200,000・メガリザードンX MUR 80,000）',
        'body': ('買取表の商品名の型番＋レアリティが一致した51枚を収録しました。高額はメガリザードンYex MUR（MC 766/742）200,000、'
                 'メガリザードンXex MUR（M2 116/080）80,000、ピカチュウex SAR（MC 764/742）60,000、メガリザードンXex SAR 48,000、'
                 'メガレックウザex MUR 48,000、メガルカリオZex MUR（M7 114/078）42,000、メガルカリオex MUR（M1L 092/063）28,000、'
                 'メガサーナイトex MUR 20,000、メガレックウザex SAR 20,000、メガゲンガーex SAR 20,000です。'),
    },
    {
        'date': ASOF, 'shop': 'フルアヘッド（郵送買取）', 'storeId': 'fullahead', 'game': 'onepiece',
        'title': 'フルアヘッドのワンピBOXは買取表に掲載がないため未収録（シングルのみ）',
        'body': ('フルアヘッドのワンピースカードゲーム買取表は、ブースター/エクストラブースター/プレミアムブースター/スタートデッキ/プロモーション/未開封商品/その他のカテゴリのみで、'
                 '未開封BOX（OP-01〜OP-18・EB・PRB）の買取価格は掲載されていません。推測値は入れず、ワンピBOXの価格は未収録のままにしています。'),
    },
    {
        'date': ASOF, 'shop': '買取ひよこ🐣', 'storeId': 'hiyoko', 'game': 'pokeca',
        'title': 'ひよこ 12/06 15:47更新：30th CELEBRATIONがシュリ有17,700・無16,300へ上がり今日の最高値',
        'body': ('買取ひよこの本日の買取強化品（15:47投稿）で30th CELEBRATIONがシュリンク有17,700・無16,300（1パック300円・10パック〜）に更新されました。'
                 '12/05の17,300／16,100から上がり、ネクストジェン17,500・EXPO16,800を抜いて30thの最高値です。'),
    },
    {
        'date': ASOF, 'shop': 'アプリ更新', 'storeId': '', 'game': 'pokeca',
        'title': 'BOX一覧を発売日の新しい順に変更（公式の発売日でreleaseを統一）',
        'body': ('ポケカ・ワンピースそれぞれ、BOXを発売日の新しい順に並べ替えました。発売日はポケモンカード公式・ONE PIECEカードゲーム公式の商品情報で確認して揃えています。'
                 'ポケカはハドウシーカー（2026-11-27）→30th CELEBRATION（2026-09-16）→ストームエメラルダ（2026-07-31）…の順、'
                 'ワンピはOP-18（2026-11-21）→EB-05/HEROINES PRECIOUS BOX（2026-10-31）→OP-17（2026-08-22）…の順です。検索のBOX一覧も発売新しい順の表示に変えました。'),
    },
]
for x in reversed(new_notices):
    notices.insert(0, x)
m['notices'] = notices

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('stores now:', len(d['stores']), 'boxes order:', [b['id'] for b in d['boxes']][:5], '...')
