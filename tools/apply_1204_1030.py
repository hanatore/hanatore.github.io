import json, re, sys

P = '/workspace/toreca-navi/data.json'
W = '/workspace/work-hanatore/20261204/'
d = json.load(open(P))
TODAY = '2026-12-04'
DRY = '--apply' not in sys.argv
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def card_by_code(code):
    for c in d['cards']:
        if (c.get('code') or '').endswith(code):
            return c
    raise KeyError(code)


def set_offer(container, storeId, price, asOf, note, url, cond=None):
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
    raise KeyError((container.get('id'), storeId, cond))


# ================= シンソク 12/04 郵送買取価格一覧 =================
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/04 郵送買取価格一覧（状態S・減額なし／10:36取得）'
shin = {'hadou': 6800, '30th': 16800, 'megabrave': 6000, 'infernox': 13000, 'terastal': 14800,
        'f151': 38000, 'blackbolt': 20000, 'whiteflare': 19000, 'rocket': 19000, 'heatwave': 16000,
        'munikis': 6500, 'ninjaspinner': 5800, 'abysseye': 5800, 'stormemerald': 6500,
        'megasymphonia': 5800, 'megadream': 10000}
for k, v in shin.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SN, SU)
# 超電ブレイカー・楽園ドラゴーナは12/04の一覧に掲載なし → 12/03値を据え置き
SUO = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
SNO = 'シンソク 12/04 郵送買取価格一覧 ワンピ（状態S・減額なし／10:37取得）'
shinop = {'op18': 5000, 'eb03': 8600, 'eb05': 6500, 'heroinesprecious': 12500, 'op17': 7100,
          'op16': 6800, 'eb04': 11400, 'eb02': 20100, 'eb01': 18200, 'op05': 38100,
          'op01': 28700, 'prb01': 17900, 'prb02': 8600}
for k, v in shinop.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SNO, SUO)

# ================= 買取ルデヤ 12/04 =================
RU = 'https://kaitori-rudeya.com/category/detail/114'
RN = 'ルデヤ公式 ポケモンカード買取価格表（2026-12-04 10:33現在）'
rud = {'hadou': 6000, '30th': 12800, 'megabrave': 6000, 'infernox': 11800, 'terastal': 12700,
       'f151': 35000, 'supervolt': 20000, 'paradise': 14500, 'blackbolt': 17400, 'whiteflare': 16200,
       'rocket': 16600, 'heatwave': 13000, 'munikis': 6000, 'ninjaspinner': 6000, 'abysseye': 6000,
       'stormemerald': 6000, 'megasymphonia': 6000, 'megadream': 7800}
for k, v in rud.items():
    set_offer(box(k), 'rudeya', v, TODAY, RN, RU)
RUO = 'https://kaitori-rudeya.com/category/detail/224'
RNO = 'ルデヤ公式 ワンピースカード買取価格表（2026-12-04 10:33現在）'
rudop = {'op18': 5800, 'eb03': 8800, 'eb05': 5800, 'op17': 6000, 'op16': 6200, 'eb04': 9600,
         'eb02': 20700, 'eb01': 15300, 'op05': 25000, 'op01': 31300, 'prb01': 15100, 'prb02': 7500}
for k, v in rudop.items():
    set_offer(box(k), 'rudeya', v, TODAY, RNO, RUO)

# ================= ラントゥ 12/04 =================
TU = 'https://runto666.com/product-category/card/'
TN = 'Runto公式HP 買取カート価格（2026-12-04 10:40取得・シュリンク有/無）'
rt = {'hadou': (6800, 6400), '30th': (16000, 15000), 'megabrave': (6500, 6000), 'infernox': (14000, 11000),
      'terastal': (15000, 13500), 'f151': (43000, 38000), 'supervolt': (23000, 18000),
      'paradise': (15000, 12000), 'blackbolt': (20000, 18000), 'whiteflare': (18000, 16000),
      'rocket': (18000, 14000), 'heatwave': (16000, 12000), 'munikis': (7000, 6500),
      'ninjaspinner': (6500, 6200), 'abysseye': (6500, 6200), 'stormemerald': (6700, 6400),
      'megasymphonia': (6000, 5700), 'megadream': (9800, 8500)}
for k, (s, o_) in rt.items():
    note_s = TN
    note_o = TN
    if k == 'f151':
        note_s += '（シュリ有43,000は在庫切れ・受付停止）'
    if k == 'stormemerald':
        note_o += '（シュリ無6,400は在庫切れ・受付停止）'
    set_offer(box(k), 'runto', s, TODAY, note_s, TU, 'sealed')
    set_offer(box(k), 'runto', o_, TODAY, note_o, TU, 'opened')
rtop = {'op18': 6500, 'eb05': 7500, 'op17': 7000, 'op16': 7000, 'eb04': 12000, 'eb03': 10000,
        'prb02': 8000, 'prb01': 18000, 'eb02': 20000, 'eb01': 15000, 'op05': 35000, 'op01': 25000}
for k, v in rtop.items():
    set_offer(box(k), 'runto', v, TODAY, TN.replace('シュリンク有/無', 'ワンピBOX'), TU)

# ================= 森森買取 12/04 =================
MU = 'https://www.morimori-kaitori.jp/category/2401'
MN = '森森買取 本日の買取価格（2026-12-04 更新／未開封BOXカテゴリ）'
mori = {'hadou': 6300, '30th': 16600, 'megabrave': 6500, 'infernox': 12000, 'terastal': 14800,
        'f151': 37500, 'supervolt': 26000, 'blackbolt': 15000, 'whiteflare': 14000, 'rocket': 16000,
        'heatwave': 16600, 'munikis': 7000, 'ninjaspinner': 6500, 'abysseye': 5600,
        'stormemerald': 6500, 'megasymphonia': 6000, 'megadream': 9800}
for k, v in mori.items():
    note = MN
    if k == 'blackbolt':
        note += '（通常BOX。デラックスBOXは21,000）'
    if k == 'whiteflare':
        note += '（通常BOX。デラックスBOXは19,000）'
    set_offer(box(k), 'morimori', v, TODAY, note, MU)
MO = 'https://www.morimori-kaitori.jp/category/2403'
MNO = '森森買取 本日の買取価格（2026-12-04 更新／ワンピースBOX）'
morop = {'op18': 4800, 'eb03': 8500, 'eb04': 13000, 'eb02': 20000, 'eb01': 19000, 'op05': 38000,
         'op01': 30000, 'prb02': 8600}
for k, v in morop.items():
    set_offer(box(k), 'morimori', v, TODAY, MNO, MO)
# op16は12/04の一覧に掲載なし → 11/30値を据え置き

# ================= トレカバンク 12/04 =================
BU = 'https://store.torecabank.com/mail_buy_list'
set_offer(box('hadou'), 'torecabank', 7000, TODAY,
          'トレカバンク郵送買取リスト（2026-12-04 10:37取得・残り99点）', BU)

# ================= 晴れる屋2 シングル 12/04 09:41 =================
h = json.load(open(W + 'h2.json'))
prods = h['products']
HR = 'https://www.hareruya2.com/pages/buying-list?series_name=mega'


def num(code):
    m = re.search(r'(\d{3}/\d{3})', code or '')
    return m.group(1) if m else None


hcount = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'] == 'hareruya2' and o['type'] == 'buy']
    if not offs:
        continue
    cn = num(c.get('code'))
    cands = [p for p in prods if p.get('collection_number') == cn]
    base = re.sub(r'(ex|EX|Zex|Z ex)$', '', c['name']).replace('（クリスタルタイプ）', '')
    pick = [p for p in cands if base[:4] in p['title']]
    assert len(pick) == 1, (c['id'], cn)
    o = offs[0]
    if o['price'] != pick[0]['buy_price']:
        changes.append((c['name'], 'hareruya2', o['price'], pick[0]['buy_price']))
    o['price'] = pick[0]['buy_price']
    o['asOf'] = TODAY
    o['source'] = 'actual'
    o['sourceUrl'] = HR
    o['note'] = '晴れる屋2 公式ポケカ買取リスト（2026/12/04 09:41更新）／' + cn
    hcount += 1
print('hareruya2 cards', hcount)

# ================= プレイズ（お宝創庫POS）12/04 10:21 =================
p = json.load(open(W + 'data_253.js'))
rows = p['rows']
PU = 'https://www.otakarasouko.com/traca_kaitori/'


def norm(s):
    return re.sub(r'[\s　]', '', s).replace('ex', '').replace('EX', '')


pcnt = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type'] == 'buy']
    if not offs:
        continue
    note0 = offs[0].get('note', '')
    m = re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})', note0) or re.search(r'／(\d{3}/\d{3})', note0)
    code = m.group(m.lastindex) if m else None
    name = norm(c['name'])
    cands = [r for r in rows if code and r[10] == code]
    pick = [r for r in cands if name and name in norm(r[0])]
    if len(pick) != 1:
        print('  playze skip', c['id'], code, len(pick))
        continue
    for o in offs:
        if o['price'] != pick[0][3]:
            changes.append((c['name'], o['storeId'], o['price'], pick[0][3]))
        o['price'] = pick[0][3]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = PU
        o['note'] = 'お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-04 10:21生成）／' + code
    pcnt += 1
print('playze cards', pcnt)

print('total changes', len(changes))
for c in changes:
    print('  ', c)
if DRY:
    print('DRY RUN')
    sys.exit(0)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('written')
