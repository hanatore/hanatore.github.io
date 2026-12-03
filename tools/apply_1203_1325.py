#!/usr/bin/env python3
# ハナトレ 2026-12-03 13:25枠：13時以降更新組（買取EXPO・ネクストジェン・シンソク昼更新・アムタフ）＋
# 朝未更新組の確認（買取ひよこ12/02 16:30の価格更新・トレカキャンプ/コダック屋/カードラボは未投稿）。
# 使い方: python3 tools/apply_1203_1325.py [--dry]
import json, sys

P = '/workspace/toreca-navi/data.json'
W = '/workspace/work-hanatore/20261203/1325/'
DRY = '--dry' in sys.argv
TODAY = '2026-12-03'
d = json.load(open(P))
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(b, storeId, price, asOf, note, url, cond='sealed'):
    for o in b['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            if o['price'] != price:
                changes.append((b['name'], storeId, cond, o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            if url:
                o['sourceUrl'] = url
            if note:
                o['note'] = note
            return o
    return None


def add_offer(b, storeId, price, asOf, note, url, cond='sealed'):
    b['offers'].append({'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
                        'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note})
    changes.append((b['name'], storeId, cond, None, price))


# ---------- 買取EXPO 大須店 12/03 13:00台（公式サイト一覧 13:29更新／X画像と一致） ----------
EX = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EXN = '買取EXPO 12/03 13:00台更新のBOX表（公式サイト一覧13:29・X画像と一致／大須店13:00-19:00）'
B = box
# (box id, シュリ有価格 or None=買取締切, シュリ無価格 or None=買取締切)
expo = {
    'hadou': (6800, 6400),
    '30th': (16200, 15200),
    'megabrave': (6000, 5700),
    'infernox': (13000, 12600),
    'terastal': (None, 14500),
    'f151': (37000, 36500),
    'supervolt': (23500, 22500),
    'paradise': (14500, 14200),
    'blackbolt': (None, 20000),
    'whiteflare': (None, 19000),
    'rocket': (None, 18000),
    'heatwave': (None, 16000),
    'munikis': (None, 6300),
    'ninjaspinner': (None, 6200),
    'abysseye': (6200, 5600),
    'stormemerald': (6500, 5200),
    'megasymphonia': (6100, 5400),
    'megadream': (9500, 8500),
}
for bid, (sealed, opened) in expo.items():
    b = B(bid)
    for cond, price in (('sealed', sealed), ('opened', opened)):
        cur = next((o for o in b['offers'] if o['storeId'] == 'expo' and o['type'] == 'buy'
                    and (o.get('cond') or 'sealed') == cond), None)
        if price is None:
            if cur:
                b['offers'].remove(cur)
                changes.append((b['name'], 'expo', cond, cur['price'], '買取締切'))
            continue
        if cur:
            set_offer(b, 'expo', price, TODAY, EXN, EX, cond)
        else:
            add_offer(b, 'expo', price, TODAY, EXN, EX, cond)

# ワンピBOX（公式サイト一覧のライブ価格。12/03のXワンピ表はまだ未投稿）
EXO = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EXON = '買取EXPO 12/03 13:29更新の公式サイト買取一覧（ワンピBOX・大須店13:00-19:00）'
expo_op = {'op18': 6900, 'eb03': 9800, 'eb05': 5800, 'op17': 7000, 'op16': 7200, 'eb04': 12700,
           'eb02': 20000, 'eb01': 18700, 'op01': 25000, 'op05': 34500, 'prb01': 17500, 'prb02': 8500}
for bid, price in expo_op.items():
    b = B(bid)
    cur = next((o for o in b['offers'] if o['storeId'] == 'expo' and o['type'] == 'buy'
                and (o.get('cond') or 'sealed') == 'sealed'), None)
    if cur:
        set_offer(b, 'expo', price, TODAY, EXON, EXO)
    else:
        add_offer(b, 'expo', price, TODAY, EXON, EXO)

# ---------- ネクストジェン 12/03 13:05前後（X画像＋本文の未開封BOX表） ----------
NG = 'https://x.com/ko7kory/status/2128340134232043840'
NGN = 'ネクストジェン 12/03 未開封BOX表（画像＋本文・店頭12:00-19:00/郵送）'
nextgen = {'hadou': 6800, '30th': 16600, 'stormemerald': 6000, 'abysseye': 5800,
           'ninjaspinner': 6200, 'munikis': 6500, 'megadream': 9200, 'infernox': 13000,
           'megabrave': 6000, 'megasymphonia': 5800}
for bid, price in nextgen.items():
    set_offer(B(bid), 'nextgen', price, TODAY, NGN, NG)

# ---------- シンソク 12/03 昼の価格改定（公式 郵送買取価格一覧・状態S） ----------
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/03 昼改定 郵送買取価格一覧（状態S・減額なし／13:30取得）'
shin = {'hadou': 6800, '30th': 16600, 'megabrave': 6000, 'infernox': 13000, 'terastal': 14800,
        'f151': 38000, 'supervolt': 25500, 'paradise': 14500, 'blackbolt': 20000,
        'whiteflare': 19000, 'rocket': 19000, 'heatwave': 16000, 'munikis': 6500,
        'ninjaspinner': 5800, 'abysseye': 5800, 'stormemerald': 6300, 'megasymphonia': 5800,
        'megadream': 9500}
for bid, price in shin.items():
    set_offer(B(bid), 'shinsoku', price, TODAY, SN, SU)
SUO = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
SION = 'シンソク 12/03 昼改定 郵送買取価格一覧 ワンピ（状態S・減額なし／13:31取得）'
shin_op = {'op18': 5000, 'eb03': 8600, 'eb05': 6500, 'heroinesprecious': 12500, 'op17': 6900,
           'op16': 6900, 'eb04': 11400, 'eb02': 20100, 'eb01': 18200, 'op05': 38100,
           'op01': 28700, 'prb01': 17900, 'prb02': 8700}
for bid, price in shin_op.items():
    set_offer(B(bid), 'shinsoku', price, TODAY, SION, SUO)

# ---------- アムタフ 名古屋大須店 12/03 12:00オープン表（数量限定・即日現金） ----------
AM = 'https://x.com/AMTAF_SHOP_2/status/2128322582286131259'
AMN = 'アムタフ 12/03 12:00オープンのBOX表（数量限定・減額査定なし／画像を原寸で目視照合）'
amtaf = {'hadou': (6800, 6300), '30th': (16000, 14000), 'megabrave': (6000, 5200),
         'infernox': (13000, 10000), 'munikis': (6000, 5000), 'ninjaspinner': (6000, 5000),
         'abysseye': (5800, 5000), 'stormemerald': (5800, 5000), 'megasymphonia': (5500, 4700),
         'megadream': (9000, 8000)}
for bid, (sealed, opened) in amtaf.items():
    set_offer(B(bid), 'amtaf', sealed, TODAY, AMN, AM, 'sealed')
    set_offer(B(bid), 'amtaf', opened, TODAY, AMN, AM, 'opened')

# ---------- 買取ひよこ 12/02 16:30の価格更新（12/03の当日表は未投稿） ----------
HY = 'https://x.com/kaitorihiyoko/status/2128020278374715871'
HYN = '買取ひよこ 12/02 16:30の価格更新ポスト（12/03の当日表は未投稿）'
set_offer(B('hadou'), 'hiyoko', 6800, '2026-12-02', HYN, HY)
set_offer(B('30th'), 'hiyoko', 16500, '2026-12-02', HYN, HY)

print('total changes', len(changes))
for c in changes:
    print('  ', c)
if DRY:
    sys.exit(0)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('written')
