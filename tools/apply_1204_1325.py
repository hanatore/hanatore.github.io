import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-04'
DRY = '--apply' not in sys.argv
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, storeId, price, asOf, note, url, cond=None, add=False):
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (cond is None or (o.get('cond') or 'sealed') == cond):
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), storeId, o.get('cond'), o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            if url:
                o['sourceUrl'] = url
            if note is not None:
                o['note'] = note
            return True
    if add:
        container['offers'].append({
            'storeId': storeId, 'type': 'buy', 'cond': cond or 'sealed', 'price': price,
            'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note,
        })
        changes.append((container.get('name') or container.get('id'), storeId, (cond or 'sealed') + '(new)', None, price))
        return True
    raise KeyError((container.get('id'), storeId, cond))


# ================= 買取EXPO 大須 公式サイト買取価格一覧（12/04 13:30 JST 更新）=================
EU = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EN = '買取EXPO公式 買取価格一覧（2026-12-04 13:30 JST更新・大須店13:00-19:00受付中）'
expo_sealed = {'hadou': 7100, '30th': 17000, 'megabrave': 6300, 'infernox': 13000, 'f151': 37000,
               'supervolt': 23500, 'paradise': 14500, 'abysseye': 6300, 'stormemerald': 7000,
               'megasymphonia': 6300, 'megadream': 9700}
for k, v in expo_sealed.items():
    set_offer(box(k), 'expo', v, TODAY, EN, EU, cond='sealed')
expo_opened = {'hadou': 6600, '30th': 15800, 'megabrave': 5800, 'infernox': 12200, 'terastal': 14000,
               'f151': 36500, 'supervolt': 22500, 'paradise': 14000, 'blackbolt': 18500,
               'whiteflare': 18000, 'rocket': 18000, 'heatwave': 15500, 'munikis': 6300,
               'ninjaspinner': 6200, 'abysseye': 5600, 'stormemerald': 5300, 'megasymphonia': 5500,
               'megadream': 8800}
for k, v in expo_opened.items():
    set_offer(box(k), 'expo', v, TODAY, EN, EU, cond='opened')
# ニンジャスピナーはシュリンク有の買取が再開（6,300）
set_offer(box('ninjaspinner'), 'expo', 6300, TODAY, EN, EU, cond='sealed', add=True)

expo_op = {'op18': 6600, 'eb03': 10200, 'eb05': 7500, 'op17': 7200, 'op16': 7400, 'eb04': 13000,
           'eb02': 20000, 'eb01': 18500, 'op05': 33000, 'op01': 25000, 'prb01': 17500, 'prb02': 8600}
for k, v in expo_op.items():
    set_offer(box(k), 'expo', v, TODAY, EN, EU, cond='sealed')

# ================= シンソク 郵送買取価格一覧（12/04 13:35取得・昼改定分）=================
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/04 郵送買取価格一覧（状態S・減額なし／13:35取得・昼改定）'
for k, v in {'30th': 17000, 'f151': 38100, 'heatwave': 16100}.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SN, SU, cond='sealed')
SUO = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
SNO = 'シンソク 12/04 郵送買取価格一覧 ワンピ（状態S・減額なし／13:35取得・昼改定）'
for k, v in {'op18': 5500, 'op16': 7100}.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SNO, SUO, cond='sealed')

# ================= ネクストジェン X @ko7kory 12/04 12:58 未開封BOX表 =================
NU = 'https://x.com/ko7kory/status/2128700467157127281'
NN = 'ネクストジェン 12/04 未開封BOX買取表（12:58投稿・画像を原寸で目視照合／川崎店12:00-19:00・大阪店12:00-20:00）'
for k, v in {'hadou': 7100, '30th': 16900, 'megabrave': 5800, 'infernox': 12800, 'munikis': 6200,
             'ninjaspinner': 6100, 'abysseye': 5800, 'stormemerald': 6000, 'megasymphonia': 5500,
             'megadream': 9000}.items():
    set_offer(box(k), 'nextgen', v, TODAY, NN, NU, cond='sealed')

# ================= 買取ひよこ X @kaitorihiyoko 12/04 12:34 本日の買取価格 =================
HU = 'https://x.com/kaitorihiyoko/status/2128694515229942188'
HN = '買取ひよこ 12/04 本日の買取価格（12:34投稿・画像4枚を原寸で目視照合／郵送のみ）'
hiyoko = {'megabrave': 6300, 'infernox': 14000, 'terastal': 14500, 'supervolt': 25000, 'paradise': 14000,
          'blackbolt': 19000, 'whiteflare': 18500, 'rocket': 18500, 'heatwave': 16000, 'munikis': 6700,
          'ninjaspinner': 6500, 'abysseye': 6000, 'stormemerald': 6000, 'megasymphonia': 5800,
          'megadream': 10000}
for k, v in hiyoko.items():
    set_offer(box(k), 'hiyoko', v, TODAY, HN, HU, cond='sealed')
set_offer(box('f151'), 'hiyoko', 37500, TODAY, HN, HU, cond='opened')
set_offer(box('hadou'), 'hiyoko', 7200, TODAY, HN, HU, cond='sealed')
set_offer(box('hadou'), 'hiyoko', 6600, TODAY, HN, HU, cond='opened')
set_offer(box('30th'), 'hiyoko', 17300, TODAY, HN, HU, cond='sealed')
set_offer(box('30th'), 'hiyoko', 16000, TODAY, HN, HU, cond='opened')
hiyoko_op = {'op18': 6600, 'eb03': 10500, 'eb05': 7500, 'op17': 6500, 'op16': 7000, 'eb04': 12700,
             'eb02': 23000, 'eb01': 20000, 'op05': 39000, 'op01': 30500, 'prb02': 8500}
for k, v in hiyoko_op.items():
    set_offer(box(k), 'hiyoko', v, TODAY, HN, HU, cond='sealed')

# ================= アムタフ名古屋大須店 X @AMTAF_SHOP_2 12/04 12:00オープンBOX表 =================
AU = 'https://x.com/AMTAF_SHOP_2/status/2128684337457700960'
AN = 'アムタフ 12/04 12:00オープンのBOX表（数量限定・減額査定なし／画像3枚を原寸で目視照合）'
amtaf = {'hadou': (7100, 6600), '30th': (16300, 14300), 'megabrave': (6000, 5200), 'infernox': (13000, 10000),
         'munikis': (6000, 5000), 'ninjaspinner': (6000, 5000), 'abysseye': (5800, 5000),
         'stormemerald': (5800, 5000), 'megasymphonia': (5500, 4700), 'megadream': (9200, 8200)}
for k, (s, o) in amtaf.items():
    set_offer(box(k), 'amtaf', s, TODAY, AN, AU, cond='sealed')
    set_offer(box(k), 'amtaf', o, TODAY, AN, AU, cond='opened')
set_offer(box('op17'), 'amtaf', 6500, TODAY, AN, AU, cond='sealed')

print('total changes', len(changes))
for c in changes:
    print('  ', c)
if DRY:
    print('DRY RUN')
    sys.exit(0)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('written')
