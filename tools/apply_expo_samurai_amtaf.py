#!/usr/bin/env python3
"""買取EXPO・買取サムライ・アムタフの2026-11-29/30時点のBOX買取価格を data.json に反映する。
出典はEXPO公式サイト買取価格一覧（2026-11-30 10:58 JST更新）と各店Xの買取表画像/投稿。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

EXPO_URL = 'https://kaitori-expo.com/expo-build/cms/buyback/'
SAMURAI_URL = 'https://x.com/kaitori_samurai/status/2126903800653054067'
SAMURAI_HADOU_URL = 'https://x.com/kaitori_samurai/status/2126972029492740580'
AMTAF_URL = 'https://x.com/AMTAF_SHOP_2/status/2126875738792133050'
AMTAF_FIX_URL = 'https://x.com/AMTAF_SHOP_2/status/2126914471239332086'

# box_id: (sealed, opened or None)
expo = {
    'hadou': (6800, 6500), '30th': (15000, 14500), 'megabrave': (6500, 6000),
    'infernox': (14800, 12200), 'terastal': (14500, 14000), 'f151': (41000, 38000),
    'supervolt': (25500, 22500), 'paradise': (15000, 14300), 'blackbolt': (22000, 21000),
    'whiteflare': (21000, 20000), 'rocket': (20500, 19000), 'heatwave': (17500, 17000),
    'munikis': (7000, 6500), 'ninjaspinner': (7000, 6500), 'abysseye': (6200, 5500),
    'stormemerald': (6300, 5200), 'megasymphonia': (6500, 5400), 'megadream': (10500, 9400),
    'op18': (6400, None), 'eb03': (9800, None), 'eb05': (7500, None), 'op17': (6700, None),
    'op16': (8000, None), 'eb04': (14200, None), 'eb02': (21500, None), 'eb01': (19500, None),
    'prb01': (19500, None), 'prb02': (9600, None),
}
expo_urls = {k: EXPO_URL for k in expo}

samurai = {
    'hadou': (6500, None), '30th': (15500, 13500), 'megabrave': (6700, 6000),
    'infernox': (14500, 11000), 'terastal': (14500, 13500), 'f151': (38000, 35000),
    'supervolt': (22000, 15000), 'paradise': (15000, None), 'blackbolt': (21500, 16000),
    'whiteflare': (20500, 15500), 'rocket': (19500, None), 'heatwave': (17500, 12000),
    'munikis': (7000, 6000), 'ninjaspinner': (7200, 6000), 'abysseye': (6500, 6000),
    'stormemerald': (6500, 6000), 'megasymphonia': (6600, 5800), 'megadream': (10400, 9600),
    'op18': (5800, None), 'op17': (6300, None), 'op16': (7800, None), 'op01': (30500, None),
    'op05': (35500, None), 'eb01': (18000, None), 'eb02': (20000, None), 'eb03': (9800, None),
    'eb04': (13200, None), 'eb05': (7000, None), 'prb01': (18000, None), 'prb02': (9600, None),
}

amtaf = {
    'hadou': (6500, 6000), '30th': (15000, 13000), 'megabrave': (6200, 5200),
    'infernox': (14500, 11500), 'terastal': (15200, None), 'f151': (40000, None),
    'supervolt': (25000, None), 'paradise': (14500, None), 'blackbolt': (21500, None),
    'whiteflare': (20000, None), 'rocket': (20500, None), 'heatwave': (17500, None),
    'munikis': (7000, 6000), 'ninjaspinner': (7300, 6300), 'abysseye': (6200, 5200),
    'stormemerald': (6000, 5500), 'megasymphonia': (6000, 5000), 'megadream': (10000, 9000),
    'op18': (5000, None), 'op17': (6000, None), 'op16': (8000, None), 'op01': (31500, None),
    'op05': (38000, None), 'eb01': (17000, None), 'eb02': (23000, None), 'eb03': (10500, None),
    'eb04': (13000, None), 'eb05': (5500, None), 'prb01': (18000, None), 'prb02': (9200, None),
}

ASOF = {'expo': '2026-11-30', 'samurai': '2026-11-29', 'amtaf': '2026-11-29'}
SOURCE_URL = {'expo': EXPO_URL, 'samurai': SAMURAI_URL, 'amtaf': AMTAF_URL}

boxes = {b['id']: b for b in d['boxes']}
added = 0
replaced = 0

for store, table in (('expo', expo), ('samurai', samurai), ('amtaf', amtaf)):
    for box_id, (sealed, opened) in table.items():
        b = boxes.get(box_id)
        if not b:
            print('missing box', box_id)
            continue
        offers = b.setdefault('offers', [])
        # 既存の同じ店の buy offer を置き換える
        offers = [o for o in offers if not (o['storeId'] == store and o.get('type') == 'buy')]
        url = SOURCE_URL[store]
        if store == 'samurai' and box_id == 'hadou':
            url = SAMURAI_HADOU_URL
        if store == 'amtaf' and box_id in ('hadou', 'abysseye', 'megabrave'):
            url = AMTAF_FIX_URL
        offers.append({'storeId': store, 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                       'asOf': ASOF[store], 'source': 'actual', 'sourceUrl': url})
        if opened:
            offers.append({'storeId': store, 'type': 'buy', 'cond': 'opened', 'price': opened,
                           'asOf': ASOF[store], 'source': 'actual', 'sourceUrl': url})
        b['offers'] = offers
        added += 1

# 店舗の確認日
for s in d['stores']:
    if s['id'] in ASOF:
        s['lastChecked'] = ASOF[s['id']]

d['meta']['updatedAt'] = '2026-11-30T11:10:00+09:00'
src = d['meta'].get('sources', [])
for line in [
    '買取EXPO 公式サイト 買取価格一覧 最終更新 2026-11-30 10:58 JST（ポケカBOX18種・ワンピBOX10種、OP-01/OP-05はBOX買取締切）',
    '買取サムライ X @kaitori_samurai 11/29買取表（BOX画像）＋同日18:30ハドウシーカー6,500円への変更投稿',
    'アムタフ X @AMTAF_SHOP_2 11/29 12時オープン買取表＋14:46の価格変更（ハドウシーカー6,500/アビスアイ6,200/メガブレイブ6,200）',
]:
    if line not in src:
        src.append(line)
d['meta']['sources'] = src
d['meta']['disclaimer'] = ('個人用プロトタイプです。価格のうち「実データ」は2026-11-27〜30に店舗X・各店サイト・集計サイトで確認した数字、'
                           '「サンプル」は画面確認用の仮値です。売る前に必ず各店の最新買取表と店頭査定を確認してください。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('boxes updated:', added)
