#!/usr/bin/env python3
"""2026-12-06 大改修:
- 全店舗に scope (aichi / national) を付与
- 秋葉原の全国店4店（ブルロケ・ホムラ秋葉原・トレカラウンジ別館・TCG DELTA）を実データで追加
- 買取チェッカーWeb版の急上昇TOP10を checkerTrends として保存
- シンソクの12/06 16:20検知分（30th/ムニキス/メガドリーム）を反映
- お知らせ・meta.updatedAt 更新
価格はすべて 2026-12-06 に各店の公式サイト/公式Xで確認した実データのみ。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
p = BASE / 'data.json'
d = json.loads(p.read_text(encoding='utf-8'))

AICHI = ['toremasu', 'torecamp', 'sanyodo', 'homura', 'hareruya2', 'clabo_osu',
         'clabo_toyohashi', 'takarajima', 'expo', 'samurai', 'amtaf', 'playze_osu',
         'playze_horita', 'playze_meieki', 'bancho', 'raion', 'kaikyo', 'koduckya',
         'replay', 'pdg', 'vault', 'girafull', 'arashi', 'torepla']
NATIONAL = ['runto', 'shinsoku', 'hiyoko', 'torecabank', 'otachu', 'nextgen',
            'morimori', 'rudeya', 'torecaclub', 'fullahead']

for s in d['stores']:
    if s['id'] in AICHI:
        s['scope'] = 'aichi'
    elif s['id'] in NATIONAL:
        s['scope'] = 'national'
    else:
        raise SystemExit('scope未割当: ' + s['id'])

AS = '2026-12-06'
BR = 'https://bluerocket-tcg.com/products'
BR30 = 'https://bluerocket-tcg.com/products/1274'
BR30O = 'https://bluerocket-tcg.com/products/1275'
HM_BOX = 'https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/'
HM_OP = 'https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/'
HM_PSA = 'https://kaitori-homura.com/column/2026/10/27/pokemon-psa10-buyback-price-list/'
TL = 'https://x.com/torecalounge4'
TD = 'https://x.com/tcgdelta'

new_stores = [
    {
        'id': 'bluerocket', 'name': 'Blue Rocket（ブルロケ）秋葉原昭和通り店', 'short': 'ブルロケ秋葉原',
        'area': '秋葉原（東京）',
        'address': '東京都千代田区神田松永町16 横川ビル1F（秋葉原駅 昭和通り口 徒歩3分）',
        'hours': '店頭買取 13:00-19:00受付／前日夜に翌日の買取表を更新',
        'tel': '', 'x': 'BR_akihabara',
        'games': ['pokeca', 'onepiece'], 'lastChecked': AS,
        'note': '公式サイトの商品ページに買取価格（税込）を掲載。シュリンク有無別で、30th CELEBRATION 17,500/16,000・ストームエメラルダ6,700/6,000・ムニキスゼロ6,500/6,300・アビスアイ（シュリ無し）5,700・EB-04 12,200・EB-01 18,500（12/06時点）。店頭は予約承認当日の持込で価格保証、郵送は当日発送で価格保証。',
        'sourceType': 'actual', 'methods': ['店頭買取', '郵送買取'], 'areaKey': '秋葉原',
        'scope': 'national', 'xBuy': 'BR_akihabara', 'buybackUrl': BR,
    },
    {
        'id': 'homura_akiba', 'name': '買取ホムラ 秋葉原店', 'short': 'ホムラ秋葉原',
        'area': '秋葉原（東京）',
        'address': '東京都千代田区外神田4-11-5 船井ビル1F（末広町駅 徒歩3分／秋葉原駅 徒歩9分）',
        'hours': '13:00-22:00（最終受付21:30・定休なし）',
        'tel': '', 'x': 'homuhomu_3150',
        'games': ['pokeca', 'onepiece'], 'lastChecked': AS,
        'note': '買取ホムラの秋葉原店（店頭）。買取価格は全店共通で、公式サイトのBOX表を毎日更新（ポケカ12/06 12:15更新・63種／ワンピ12/06 12:15更新）。三十年BOXは17,500/16,000、ハドウシーカー6,700/6,000、151はシュリンク無し30,000、メガドリームex 10,400/9,000。PSA10表は11/21 14:19更新分。シュリンク有は減額ゼロ対象・5BOX以上で送料無料。',
        'sourceType': 'actual', 'methods': ['店頭買取', '郵送買取'], 'areaKey': '秋葉原',
        'scope': 'national', 'xBuy': 'homuhomu_3150',
        'buybackUrl': HM_BOX,
    },
    {
        'id': 'torecalounge', 'name': 'トレカラウンジ別館 買取センター（秋葉原）', 'short': 'トレカラウンジ別館',
        'area': '秋葉原（東京）',
        'address': '東京都千代田区外神田4-9-2 千住ビル5 2F（末広町駅 徒歩1分／秋葉原駅 徒歩7分）',
        'hours': '11:00-20:00（買取受付11:30-18:30・予約不要・お一人様20点まで）',
        'tel': '', 'x': 'torecalounge4',
        'games': ['pokeca'], 'lastChecked': AS,
        'note': '公式X @torecalounge4 の12/06 BOX買取表（シュリンク有/無）から収録。30th CELEBRATION 17,600/15,400・151 40,000/30,000・テラスタルフェスex 15,500/13,500・超電ブレイカー23,500/21,600・メガドリームex 10,600/8,600・ムニキスゼロ6,500/6,000。ひどい箱つぶれ・破れ以外は満額買取、店頭で即現金。ハドウシーカーは12/06表に掲載なし。',
        'sourceType': 'actual', 'methods': ['店頭買取'], 'areaKey': '秋葉原',
        'scope': 'national', 'xBuy': 'torecalounge4',
    },
    {
        'id': 'tcgdelta', 'name': 'TCG DELTA 秋葉原店', 'short': 'TCG DELTA',
        'area': '秋葉原（東京）',
        'address': '東京都千代田区外神田3-5-1 エトランゼ18 5F（秋葉原駅 徒歩7分／末広町駅 徒歩4分）',
        'hours': '13:00-21:00（木曜定休・買取受付13:00-20:30）',
        'tel': '', 'x': 'tcgdelta',
        'games': ['pokeca'], 'lastChecked': AS,
        'note': '公式X @tcgdelta の12/06 BOX買取表（テキスト）から収録。ハドウシーカー6,500・30th CELEBRATION 16,600・ストームエメラルダ6,600・ムニキスゼロ6,300・メガドリームex 10,000・超電ブレイカー24,000・楽園ドラゴーナ14,000。50万円以上は振込対応、上限に達し次第終了。',
        'sourceType': 'actual', 'methods': ['店頭買取'], 'areaKey': '秋葉原',
        'scope': 'national', 'xBuy': 'tcgdelta',
    },
]
d['stores'].extend(new_stores)

BOX_OFFERS = {
    'bluerocket': {
        '30th': [('sealed', 17500, BR30, 'ブルロケ秋葉原 公式商品ページ（12/06・シュリンク有）'),
                 ('opened', 16000, BR30O, 'ブルロケ秋葉原 公式商品ページ（12/06・シュリンク無し）')],
        'stormemerald': [('sealed', 6700, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・シュリンク有）'),
                         ('opened', 6000, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・シュリンク無し）')],
        'abysseye': [('opened', 5700, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・シュリンク無しのみ）')],
        'munikis': [('sealed', 6500, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・シュリンク有）'),
                    ('opened', 6300, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・シュリンク無し）')],
        'eb04': [('sealed', 12200, BR, 'ブルロケ秋葉原 公式買取ページ（12/06・OP-14/15と同列の買取表）')],
        'eb01': [('sealed', 18500, BR, 'ブルロケ秋葉原 強化買取（12/06・シュリンク有）')],
    },
    'homura_akiba': {
        'hadou': [('sealed', 6700, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                  ('opened', 6000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        '30th': [('sealed', 17500, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                 ('opened', 16000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'stormemerald': [('sealed', 6700, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                         ('opened', 6000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'abysseye': [('sealed', 6000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                     ('opened', 5700, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'munikis': [('sealed', 6500, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                    ('opened', 6300, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'megadream': [('sealed', 10400, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                      ('opened', 9000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'megabrave': [('sealed', 6000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                      ('opened', 5800, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'megasymphonia': [('sealed', 6000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                          ('opened', 5800, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'heatwave': [('sealed', 16000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                     ('opened', 15200, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'terastal': [('sealed', 15200, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                     ('opened', 14100, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'supervolt': [('sealed', 23500, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                      ('opened', 22500, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'paradise': [('sealed', 14500, HM_BOX, 'ホムラ 12/06 12:15 BOX表（全店共通・減額ゼロ）'),
                     ('opened', 14000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無し）')],
        'f151': [('opened', 30000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無しのみ）')],
        'blackbolt': [('opened', 17000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無しのみ）')],
        'whiteflare': [('opened', 16000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無しのみ）')],
        'rocket': [('opened', 15000, HM_BOX, 'ホムラ 12/06 12:15 BOX表（シュリンク無しのみ）')],
        'op18': [('sealed', 6300, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'op17': [('sealed', 6500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'eb04': [('sealed', 12200, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'prb02': [('sealed', 8500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'prb01': [('sealed', 17500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'eb03': [('sealed', 8500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'eb02': [('sealed', 20000, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'eb01': [('sealed', 18500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'op05': [('sealed', 38000, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
        'op01': [('sealed', 28500, HM_OP, 'ホムラ 12/06 12:15 ワンピBOX表（全店共通）')],
    },
    'torecalounge': {
        '30th': [('sealed', 17600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                 ('opened', 15400, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'f151': [('sealed', 40000, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                 ('opened', 30000, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'terastal': [('sealed', 15500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                     ('opened', 13500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'supervolt': [('sealed', 23500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                      ('opened', 21600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'paradise': [('sealed', 14800, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                     ('opened', 13400, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'rocket': [('sealed', 19000, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                   ('opened', 14400, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'blackbolt': [('sealed', 21200, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                      ('opened', 16300, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'whiteflare': [('sealed', 19200, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                       ('opened', 15400, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'infernox': [('sealed', 14500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                     ('opened', 9600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'megadream': [('sealed', 10600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                      ('opened', 8600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'munikis': [('sealed', 6500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                    ('opened', 6000, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'ninjaspinner': [('sealed', 6400, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                         ('opened', 6200, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'abysseye': [('sealed', 5800, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                     ('opened', 5500, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'stormemerald': [('sealed', 6300, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                         ('opened', 5800, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'megabrave': [('sealed', 6300, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                      ('opened', 5600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'megasymphonia': [('sealed', 5900, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                          ('opened', 5600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
        'heatwave': [('sealed', 16600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク有）'),
                     ('opened', 14600, TL, 'トレカラウンジ別館 12/06 BOX表（シュリンク無し）')],
    },
    'tcgdelta': {
        'hadou': [('sealed', 6500, TD, 'TCG DELTA 12/06 BOX買取表')],
        '30th': [('sealed', 16600, TD, 'TCG DELTA 12/06 BOX買取表')],
        'stormemerald': [('sealed', 6600, TD, 'TCG DELTA 12/06 BOX買取表')],
        'abysseye': [('sealed', 5800, TD, 'TCG DELTA 12/06 BOX買取表')],
        'ninjaspinner': [('sealed', 5800, TD, 'TCG DELTA 12/06 BOX買取表')],
        'munikis': [('sealed', 6300, TD, 'TCG DELTA 12/06 BOX買取表')],
        'megadream': [('sealed', 10000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'infernox': [('sealed', 13000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'megasymphonia': [('sealed', 5800, TD, 'TCG DELTA 12/06 BOX買取表')],
        'megabrave': [('sealed', 6000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'whiteflare': [('sealed', 19000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'blackbolt': [('sealed', 20000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'rocket': [('sealed', 19000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'heatwave': [('sealed', 16000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'terastal': [('sealed', 14500, TD, 'TCG DELTA 12/06 BOX買取表')],
        'supervolt': [('sealed', 24000, TD, 'TCG DELTA 12/06 BOX買取表')],
        'paradise': [('sealed', 14000, TD, 'TCG DELTA 12/06 BOX買取表')],
    },
}

box_by_id = {b['id']: b for b in d['boxes']}
added = 0
for sid, boxes in BOX_OFFERS.items():
    for bid, offers in boxes.items():
        b = box_by_id.get(bid)
        if not b:
            raise SystemExit('BOX不明: ' + bid)
        if any(o['storeId'] == sid for o in b['offers']):
            raise SystemExit(f'重複: {sid} / {bid}')
        for cond, price, url, note in offers:
            b['offers'].append({
                'storeId': sid, 'type': 'buy', 'cond': cond, 'price': price,
                'asOf': AS, 'source': 'actual', 'sourceUrl': url, 'note': note,
            })
            added += 1

PSA_OFFERS = [
    # (psaCardId, price, note)
    ('psa-s8b-umbreon-vmax-245', 29000, 'ブラッキーVMAX CSR S8b 245/184'),
    ('psa-s8b-mimikyu-v-233', 24000, 'ミミッキュV CSR S8b 233/184'),
    ('psa-s12a-mewtwo-vstar-221', 24000, 'ミュウツーVSTAR SAR s12a 221/172'),
    ('psa-s12a-charizard-vstar-212', 23500, 'リザードンVSTAR SAR s12a 212/172'),
    ('psa-sv2a-mew-ex-208', 18000, 'ミュウex UR SV2a 208/165'),
    ('psa-m1l-mega-venusaur-087', 10000, 'メガフシギバナex SAR M1L 087/063'),
]
psa_by_id = {c['id']: c for c in d['psaCards']}
for pid, price, note in PSA_OFFERS:
    c = psa_by_id[pid]
    if any(o['storeId'] == 'homura_akiba' for o in c['offers']):
        raise SystemExit('PSA重複: ' + pid)
    c['offers'].append({
        'storeId': 'homura_akiba', 'type': 'buy', 'price': price, 'asOf': '2026-11-21',
        'source': 'actual', 'sourceUrl': HM_PSA,
        'note': 'ホムラ PSA10買取表 11/21 14:19時点（全店共通）・' + note,
    })

# ---- シンソク 12/06 16:20検知分 ----
SHIN = {'30th': 17300, 'munikis': 6400, 'megadream': 10300}
for bid, price in SHIN.items():
    b = box_by_id[bid]
    for o in b['offers']:
        if o['storeId'] == 'shinsoku' and o.get('cond') == 'sealed':
            o['price'] = price
            o['asOf'] = AS
            o['note'] = o['note'].replace('10:36時点', '16:20検知分→16:30再確認')
            o['note'] = o['note'].replace('12/06 郵送買取価格一覧', '12/06 16:20検知分 郵送買取価格一覧')

# ---- 買取チェッカー Web版 急上昇TOP10 ----
d['checkerTrends'] = {
    'source': '買取チェッカー Web版',
    'sourceUrl': 'https://kaitori-checker.com/',
    'fetchedAt': '2026-12-06T16:50:00+09:00',
    'note': '急上昇＝直近48時間で買取価格を引き上げた店舗数が多い順。表示は最高買取価格のみ（店舗別の価格・条件は買取チェッカーで確認）。',
    'pokeca': [
        {'rank': 1, 'name': 'MEGA 拡張パック 30th CELEBRATION', 'storesUp': 26, 'price': 18000, 'changePct': None},
        {'rank': 2, 'name': 'レックウザVMAX 252/184', 'storesUp': 25, 'price': 28000, 'changePct': 3.8},
        {'rank': 3, 'name': 'メガジガルデex 117/080', 'storesUp': 25, 'price': 59000, 'changePct': None},
        {'rank': 4, 'name': 'サンダーex 204/165', 'storesUp': 23, 'price': 23500, 'changePct': 4.7},
        {'rank': 5, 'name': 'リーフィアVSTAR 210/172', 'storesUp': 22, 'price': 14500, 'changePct': 11.5},
        {'rank': 6, 'name': 'ギラティナV 111/100', 'storesUp': 22, 'price': 246000, 'changePct': 0.8},
        {'rank': 7, 'name': 'ブースターex 202/187', 'storesUp': 21, 'price': 14300, 'changePct': 1.5},
        {'rank': 8, 'name': 'エーフィex 211/187', 'storesUp': 21, 'price': 18100, 'changePct': None},
        {'rank': 9, 'name': 'マリィ 198/190', 'storesUp': 21, 'price': 24300, 'changePct': None},
        {'rank': 10, 'name': 'ピカチュウV 104/100', 'storesUp': 21, 'price': 52800, 'changePct': 3.5},
    ],
    'onepiece': [
        {'rank': 1, 'name': 'ポートガス・D・エース OP13-119', 'storesUp': 9, 'price': 176000, 'changePct': 7.5},
        {'rank': 2, 'name': 'ポートガス・D・エース OP02-013', 'storesUp': 9, 'price': 194000, 'changePct': 8.0},
        {'rank': 3, 'name': 'ブースターパック 王族の血統', 'storesUp': 8, 'price': 11700, 'changePct': None},
        {'rank': 4, 'name': 'ナミ OP01-016', 'storesUp': 8, 'price': 130000, 'changePct': 4.0},
        {'rank': 5, 'name': 'シャンクス OP01-120', 'storesUp': 8, 'price': 190000, 'changePct': 2.3},
        {'rank': 6, 'name': 'モンキー・D・ルフィ OP13-118', 'storesUp': 7, 'price': 351000, 'changePct': 7.2},
        {'rank': 7, 'name': 'ユースタス・キッド OP05-074', 'storesUp': 7, 'price': 89800, 'changePct': None},
        {'rank': 8, 'name': 'トラファルガー・ロー OP05-069', 'storesUp': 7, 'price': 130000, 'changePct': None},
        {'rank': 9, 'name': 'モンキー・D・ルフィ OP05-119', 'storesUp': 7, 'price': 1100000, 'changePct': 13.9},
        {'rank': 10, 'name': 'トニートニー・チョッパー EB01-006', 'storesUp': 7, 'price': 275000, 'changePct': None},
    ],
}

# ---- お知らせ ----
d['notices'].insert(0, {
    'date': AS, 'shop': '大改修', 'game': '', 'storeId': '',
    'title': '12/06 大改修：📍愛知 ↔ 🗾全国をワンタップ切替・秋葉原4店を追加・買取チェッカー急上昇TOP10',
    'body': '画面上部の「📍 愛知／🗾 全国」で、ランキング・価格差・検索・店舗一覧がまるごと切り替わるようになりました（愛知＝愛知の店頭買取24店、全国＝郵送・秋葉原など全38店）。全国側に秋葉原の実データ4店（ブルロケ・ホムラ秋葉原・トレカラウンジ別館・TCG DELTA）を追加し、30th CELEBRATION 17,600〜17,500・151 40,000など公式サイト/公式Xの数値を収録。「🗾 全国」には買取チェッカーWeb版の急上昇TOP10（ポケカ・ワンピ）も参考表示します。シンソクは16:20検知分で30th 17,300・ムニキスゼロ6,400・メガドリームex 10,300に更新。',
})

d['meta']['updatedAt'] = '2026-12-06T17:05:00+09:00'
d['meta']['disclaimer'] = ('個人用プロトタイプです。掲載価格は2026-11-27〜12-06に店舗X・各店公式サイト・集計サイト・お宝創庫グループPOSで確認した実データのみを収録しています（未確認店舗は空欄）。'
                          '秋葉原の追加4店は各店の公式サイト/公式Xの買取表（12/06時点）から収録し、ホムラは全店共通価格です。'
                          'PSA10は鑑定品の買取価格で、ケース割れ・インクド・日焼け・旧ラベルなどで減額・返却になることがあります。売る前に必ず各店の最新買取表と店頭査定を確認してください。')

d['meta'].setdefault('sources', [])
d['meta']['sources'] += [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式サイト買取価格（12/06時点・30th 17,500/16,000・ストームエメラルダ6,700/6,000・ムニキスゼロ6,500/6,300・EB-04 12,200・EB-01 18,500／https://bluerocket-tcg.com/products）',
    '買取ホムラ ポケカBOX買取表 2026年12月6日 12:15更新（63種・シュリンク有無別・全店共通／https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/）／ワンピBOX表 同日12:15更新／PSA10表 11/21 14:19更新',
    'トレカラウンジ別館買取センター 公式X @torecalounge4 2026-12-06 BOX買取表（シュリンク有/無・30th 17,600/15,400・151 40,000/30,000・テラスタルフェスex 15,500/13,500／https://x.com/torecalounge4）',
    'TCG DELTA 秋葉原店 公式X @tcgdelta 2026-12-06 BOX買取表（ハドウシーカー6,500・30th 16,600・超電ブレイカー24,000・楽園ドラゴーナ14,000／https://x.com/tcgdelta）',
    '買取チェッカー Web版 トレンドランキング「急上昇」ポケカ・ワンピ各TOP10（2026-12-06 16:50取得・最高買取価格／https://kaitori-checker.com/）',
    'シンソク 郵送買取価格一覧 16:20検知分（16:30再確認：30th CELEBRATION 17,300・ムニキスゼロ6,400・MEGAドリームex 10,300／https://shinsoku-tcg.com/yuso-kaitori）',
]

p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('stores', len(d['stores']), '/ box offers added', added, '/ psa added', len(PSA_OFFERS))
print('aichi', sum(1 for s in d['stores'] if s['scope'] == 'aichi'),
      'national', sum(1 for s in d['stores'] if s['scope'] == 'national'))
