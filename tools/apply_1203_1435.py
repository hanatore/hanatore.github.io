#!/usr/bin/env python3
# ハナトレ 2026-12-03 14:35枠：14時以降更新組（買取サムライ・買取番長・KoDuckYa・買取ひよこ）
# ＋午後追加（トレマス M7 12/02更新版）。GIRAFULL・竜星の嵐・AMTAF はポケカBOXの新規表なし。
# 使い方: python3 tools/apply_1203_1435.py [--dry]
import json, sys

P = '/workspace/toreca-navi/data.json'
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
    b['offers'].append({'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
                        'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note})
    changes.append((b['name'], storeId, cond, None, price))
    return b['offers'][-1]


def card_by_code(code):
    for c in d['cards']:
        if c.get('game') == 'pokeca' and (c.get('code') or '').replace('M7 ', '').strip() == code:
            return c
    raise KeyError(code)


def set_card_offer(c, storeId, price, asOf, note, url):
    for o in c['offers']:
        if o['storeId'] == storeId and o.get('type') == 'buy':
            if o['price'] != price:
                changes.append((c['name'], storeId, c.get('code'), o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            o['sourceUrl'] = url
            o['note'] = note
            return o
    raise KeyError((c['id'], storeId))


# ================= 買取サムライ 12/03 13:59（ポケモン①・ワンピ） =================
SU = 'https://x.com/kaitori_samurai/status/2128353507069833455'
SN = '買取サムライ 12/03 14:00頃のBOX買取表（ポケモン①・X画像と目視照合／持ち込み14-19時・規定数で締切）'
sam = {
    'hadou': (7000, 6000), '30th': (16600, 14500), 'megabrave': (6500, 5400),
    'infernox': (13000, 10000), 'terastal': (14000, 13000), 'f151': (35000, 32000),
    'supervolt': (22000, 15000), 'paradise': (14500, None), 'blackbolt': (20000, 16000),
    'whiteflare': (19000, 15500), 'rocket': (18000, None), 'heatwave': (16200, 12000),
    'munikis': (6300, 5800), 'ninjaspinner': (6300, 5800), 'abysseye': (6500, 5400),
    'stormemerald': (6700, 5200), 'megasymphonia': (6500, 5400), 'megadream': (9700, 8500),
}
for k, (s, o) in sam.items():
    set_offer(box(k), 'samurai', s, TODAY, SN, SU, 'sealed')
    if o is not None:
        set_offer(box(k), 'samurai', o, TODAY, SN, SU, 'opened')

SUN = '買取サムライ 12/03 14:00頃のワンピBOX買取表（X画像と目視照合）'
sam_op = {'op18': 6800, 'op17': 7000, 'eb05': 6500, 'op01': 25000, 'op05': 32000,
          'eb01': 17000, 'eb02': 19000, 'eb03': 10000, 'eb04': 12500,
          'prb01': 17000, 'prb02': 9000, 'op16': 7300}
for k, v in sam_op.items():
    set_offer(box(k), 'samurai', v, TODAY, SUN, SU, 'sealed')

# ================= 買取番長 12/03 14:04 =================
BU = 'https://x.com/KaitoriBancho/status/2128354593482613151'
BN = '買取番長 12/03 14:04のポケカ買取表（シュリ有=上段／無=下段・X画像と目視照合）'
ban = {
    'hadou': (6800, 6300), 'megadream': (9000, 8500), 'blackbolt': (20000, 15000),
    'whiteflare': (19500, 14500), 'heatwave': (17000, 12000), 'rocket': (19000, 14500),
    'terastal': (14000, 11500), 'supervolt': (25100, 16000), 'paradise': (14500, 10000),
    'munikis': (6500, 6200), 'ninjaspinner': (6000, 5800), 'abysseye': (6200, 5500),
    'stormemerald': (6300, 5200), 'infernox': (13000, 9000),
}
for k, (s, o) in ban.items():
    set_offer(box(k), 'bancho', s, TODAY, BN, BU, 'sealed')
    set_offer(box(k), 'bancho', o, TODAY, BN, BU, 'opened')
for k, s in {'megabrave': 6000, 'megasymphonia': 5800}.items():
    set_offer(box(k), 'bancho', s, TODAY, BN, BU, 'sealed')

B30 = 'https://x.com/KaitoriBancho/status/2128354714920329302'
B30N = '買取番長 12/03 14:04の30th CELEBRATION買取（シュリ有=上段／無=下段・X画像と目視照合）'
set_offer(box('30th'), 'bancho', 16000, TODAY, B30N, B30, 'sealed')
set_offer(box('30th'), 'bancho', 15200, TODAY, B30N, B30, 'opened')

BOP = 'https://x.com/KaitoriBancho/status/2128354199415202278'
set_offer(box('op18'), 'bancho', 6600, TODAY, '買取番長 12/03 14:02のワンピ買取表（OP-18 未開封BOX・画像と目視照合）', BOP, 'sealed')

# ================= KoDuckYa 大須 12/03 14:23 減額なしBOX表 =================
KU = 'https://x.com/KoDuckYa/status/2128359394153025937'
KN = 'KoDuckYa大須 12/03 14:23の減額なしBOX買取表（店頭のみ・X画像と目視照合）'
kod = {
    '30th': 15600, 'f151': 31500, 'heatwave': 15000, 'blackbolt': 18000,
    'megabrave': 5800, 'megasymphonia': 5600, 'infernox': 12000, 'supervolt': 20000,
    'abysseye': 5600, 'stormemerald': 6000, 'rocket': 17000, 'whiteflare': 18000,
    'paradise': 13500, 'munikis': 6000, 'ninjaspinner': 6000, 'megadream': 9200,
}
for k, v in kod.items():
    set_offer(box(k), 'koduckya', v, TODAY, KN, KU, 'sealed')

# ================= 買取ひよこ 12/03 14:19-14:21 価格更新 =================
HU = 'https://x.com/kaitorihiyoko/status/2128359025653981608'
HN = '買取ひよこ 12/03 14:19-14:21の価格更新ポスト（BOX・パック／郵送）'
set_offer(box('hadou'), 'hiyoko', 7000, TODAY, HN, HU, 'sealed')
set_offer(box('hadou'), 'hiyoko', 6400, TODAY, HN, HU, 'opened')
H30 = 'https://x.com/kaitorihiyoko/status/2128358435532198149'
H30N = '買取ひよこ 12/03 14:19の30th CELEBRATION価格更新ポスト（シュリ有16,700／無15,700）'
set_offer(box('30th'), 'hiyoko', 16700, TODAY, H30N, H30, 'sealed')
set_offer(box('30th'), 'hiyoko', 15700, TODAY, H30N, H30, 'opened')

# ================= トレマス 12/02更新版 M7 WANTED（12/03 11:00投稿） =================
TU = 'https://x.com/TCG_Master_Osu/status/2128308246557430142'
TN = 'トレマス 12/02更新版 M7ハドウシーカーWANTED（12/03 11:00投稿・X画像と目視照合）'
toremasu = {'114/078': 42000, '111/078': 4000, '110/078': 9000, '112/078': 2300,
            '108/078': 3800, '105/078': 750, '096/078': 1500, '085/078': 250}
for code, price in toremasu.items():
    set_card_offer(card_by_code(code), 'toremasu', price, '2026-12-02', TN, TU)

print('total changes', len(changes))
for c in changes:
    print('  ', c)
if DRY:
    sys.exit(0)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('written')
