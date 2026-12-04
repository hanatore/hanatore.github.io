#!/usr/bin/env python3
# ハナトレ 2026-12-04 14:35枠：14時以降更新組（買取サムライ・買取番長・KoDuckYa大須）
# GIRAFULL・竜星の嵐・AMTAF（12時表は13:25枠で反映済み）・トレカキャンプ・カードラボ大須・トレマスは
# 14:45時点でポケカBOX/シングルの当日表が出ていないため据え置き。
# 使い方: python3 tools/apply_1204_1435.py [--dry]
import json, sys

P = '/workspace/toreca-navi/data.json'
DRY = '--dry' in sys.argv
TODAY = '2026-12-04'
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


# ================= 買取サムライ 12/04 13:58（ポケモン①・ワンピ） =================
SU = 'https://x.com/kaitori_samurai/status/2128715663946715246'
SN = '買取サムライ 12/04 13:58投稿のBOX買取表（ポケモン①・X画像を原寸で目視照合／持ち込み14-19時・規定数で締切）'
sam = {
    'hadou': (7100, 6300), '30th': (17000, 15000), 'megabrave': (6200, 5400),
    'infernox': (12800, 10000), 'terastal': (14000, 13000), 'f151': (35000, 32000),
    'supervolt': (22000, 15000), 'paradise': (14500, None), 'blackbolt': (20000, 16000),
    'whiteflare': (19000, 15500), 'rocket': (18000, None), 'heatwave': (16200, 12000),
    'munikis': (6300, 5800), 'ninjaspinner': (6300, 5800), 'abysseye': (6500, 5600),
    'stormemerald': (6800, 5300), 'megasymphonia': (6200, 5400), 'megadream': (9800, 8500),
}
for k, (s, o) in sam.items():
    set_offer(box(k), 'samurai', s, TODAY, SN, SU, 'sealed')
    if o is not None:
        set_offer(box(k), 'samurai', o, TODAY, SN, SU, 'opened')

SUN = '買取サムライ 12/04 13:58投稿のワンピBOX買取表（X画像を原寸で目視照合）'
sam_op = {'op18': 6600, 'eb05': 7000, 'eb04': 13000, 'op17': 7000, 'op01': 25000,
          'op05': 32000, 'eb02': 19000, 'op16': 7300, 'prb01': 17000, 'prb02': 9000}
for k, v in sam_op.items():
    set_offer(box(k), 'samurai', v, TODAY, SUN, SU, 'sealed')

# ================= 買取番長 12/04 14:08〜14:09 =================
BU = 'https://x.com/KaitoriBancho/status/2128718318832120099'
BN = '買取番長 12/04 14:08のポケカ買取表（シュリ有=上段／無=下段・X画像を原寸で目視照合）'
ban = {
    'hadou': (7100, 6500), 'megadream': (9000, 8500), 'blackbolt': (20000, 15000),
    'whiteflare': (19500, 14500), 'heatwave': (17000, 12000), 'rocket': (19000, 14500),
    'terastal': (14000, 11500), 'supervolt': (25200, 16000), 'paradise': (14500, 10000),
    'munikis': (6500, 6200), 'ninjaspinner': (6300, 5500), 'abysseye': (6300, 5500),
    'stormemerald': (6800, 5800), 'infernox': (13000, 9000),
}
for k, (s, o) in ban.items():
    set_offer(box(k), 'bancho', s, TODAY, BN, BU, 'sealed')
    set_offer(box(k), 'bancho', o, TODAY, BN, BU, 'opened')
for k, s in {'megabrave': 6200, 'megasymphonia': 6000}.items():
    set_offer(box(k), 'bancho', s, TODAY, BN, BU, 'sealed')

B30 = 'https://x.com/KaitoriBancho/status/2128718471353757917'
B30N = '買取番長 12/04 14:09の30th CELEBRATION買取（シュリ有17,000／無15,800・画像と目視照合）'
set_offer(box('30th'), 'bancho', 17000, TODAY, B30N, B30, 'sealed')
set_offer(box('30th'), 'bancho', 15800, TODAY, B30N, B30, 'opened')

BOP = 'https://x.com/KaitoriBancho/status/2128718099759411418'
BOPN = '買取番長 12/04 14:08のワンピ買取表（BOXテープ付き／カートン・X画像を原寸で目視照合）'
ban_op = {'op18': 6600, 'op17': 7500, 'eb05': 7600, 'op05': 35000, 'eb02': 20000,
          'eb04': 12000, 'prb01': 17500, 'prb02': 9000, 'op01': 30000}
for k, v in ban_op.items():
    set_offer(box(k), 'bancho', v, TODAY, BOPN, BOP, 'sealed')

# ================= KoDuckYa 大須 12/04 14:10 減額なしBOX表 =================
KU = 'https://x.com/KoDuckYa/status/2128718683568799998'
KN = 'KoDuckYa大須 12/04 14:10の減額なしBOX買取表（店頭のみ・X画像を原寸で目視照合）'
kod = {'hadou': 6500, '30th': 16000, 'megadream': 9300, 'infernox': 11800}
for k, v in kod.items():
    set_offer(box(k), 'koduckya', v, TODAY, KN, KU, 'sealed')

print('total changes', len(changes))
for c in changes:
    print('  ', c)
if DRY:
    sys.exit(0)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('written')
