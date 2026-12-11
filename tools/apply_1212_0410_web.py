# -*- coding: utf-8 -*-
"""2026-12-12 04:10枠: Web組10分監視（04:09検知）の4店舗を実ページで取り直して反映。

取得（2026-12-12 04:12〜04:17 JST）:
  シンソク   /api/items（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件）
             変更20件は /yuso-kaitori/items/{id} の買取価格表示（18件）と /yuso-kaitori・/yuso-kaitori/onepiece の一覧（OP-18/OP-17）で一致確認
  買取EXPO   https://kaitori-expo.com/expo-build/cms/buyback/ をブラウザで表示した実DOM
             最終更新 2026-12-12 04:14 JST・全1,047商品（ポケカ287・ワンピ90・PSA 543）
  おたちゅう https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/ （2026年12月11日）
             /onepiecscardgame-box/（2026年12月9日）・/psa-pokemon-cards/（2026年12月9日）
  ブルロケ   https://bluerocket-tcg.com/products?page=1..10 （10ページ182商品・data-product-price＝買取金額（税込））
"""
import datetime
import json
import pathlib
import re
import html as htmlmod
import ast

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work/1212-0410')
TODAY = '2026-12-12'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_EX = 'https://kaitori-expo.com/expo-build/cms/buyback/'
U_OT = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
U_OT_OP = 'https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/'
U_OT_PSA = 'https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/'
U_BR = 'https://bluerocket-tcg.com/products'

NOTE_SK = ('シンソク 12/12 04:10 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・'
           'HEROINES PRECIOUSを全件照合）')
NOTE_SK_PSA = ('シンソク 12/12 04:10 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
               '（型番 {model}）')
NOTE_EX = '買取EXPO公式 買取価格一覧（2026-12-12 04:14 JST更新・大須店13:00-19:00）'
NOTE_EX_PSA = '買取EXPO公式 買取価格一覧 PSA10（2026-12-12 04:14 JST更新・型番一致）'
NOTE_OT_PK = ('おたちゅう。ポケカBOX買取表（12/11更新・全378行／12/12 04:15再取得・'
              'シュリンク有無36件を実HTMLと突合）')
NOTE_OT_OP = 'おたちゅう。ワンピBOX買取表（12/09更新・行12/02／12/12 04:16再取得）'
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/12 04:16再取得・一覧10ページ182商品／'
           '買取金額（税込）で掲載38SKUを照合）')

# ============ シンソク ============
API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))
_tree = ast.parse((BASE / 'tools' / 'apply_1210_1100_shinsoku.py').read_text(encoding='utf-8'))
_maps = {}
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and getattr(_n.targets[0], 'id', '') in ('BOXMAP', 'PSAMAP'):
        _maps[_n.targets[0].id] = ast.literal_eval(_n.value)
BOXMAP, PSAMAP = _maps['BOXMAP'], _maps['PSAMAP']

sk_box_items = {}
for it in API['ポケモン_BOX'] + API['ワンピース_BOX'] + API['HEROINES']:
    sk_box_items.setdefault(it['name'], []).append(it)
sk_psa_items = API['ポケモン_PSA']

sk_boxes = {}
for bid, model in BOXMAP.items():
    vals = {x['postal_purchase_price_s'] for x in sk_box_items[model]}
    if len(vals) != 1 or None in vals:
        raise SystemExit(f'shinsoku ambiguous {bid} {model} {vals}')
    sk_boxes[bid] = int(vals.pop())

sk_psa = {}
for cid, (model, nm, rar) in PSAMAP.items():
    cand = [i for i in sk_psa_items if str(i.get('modelno')) == model and i['name'] == nm
            and (rar is None or (i.get('rarity') or '') == rar)
            and 'psa10' in [t['slug'] for t in i.get('tags', [])]]
    if len(cand) != 1 or cand[0].get('postal_purchase_price_s') is None:
        raise SystemExit(f'shinsoku psa {cid} {model} {nm}: {len(cand)}')
    sk_psa[cid] = (int(cand[0]['postal_purchase_price_s']), model)

# ============ 買取EXPO（ブラウザ実DOMのカード表示） ============
expo_boxes = {
    ('hadou', 'sealed'): 6600, ('hadou', 'opened'): 6200,
    ('30th', 'sealed'): 18500, ('30th', 'opened'): 17100,
    ('stormemerald', 'sealed'): 6300, ('stormemerald', 'opened'): 5700,
    ('abysseye', 'sealed'): 7000, ('abysseye', 'opened'): 5700,
    ('ninjaspinner', 'sealed'): 6500, ('ninjaspinner', 'opened'): 5800,
    ('munikis', 'sealed'): 6000, ('munikis', 'opened'): 5700,
    ('megadream', 'sealed'): 10900, ('megadream', 'opened'): 10000,
    ('infernox', 'sealed'): 13000, ('infernox', 'opened'): 12000,
    ('megabrave', 'sealed'): 7000, ('megabrave', 'opened'): 6700,
    ('megasymphonia', 'sealed'): 7000, ('megasymphonia', 'opened'): 6000,
    ('blackbolt', 'sealed'): 19000, ('blackbolt', 'opened'): 18300,
    ('whiteflare', 'sealed'): 17500, ('whiteflare', 'opened'): 17000,
    ('rocket', 'sealed'): 17500, ('rocket', 'opened'): 17000,
    ('heatwave', 'sealed'): 15300, ('heatwave', 'opened'): 15000,
    ('terastal', 'sealed'): 14500, ('terastal', 'opened'): 14200,
    ('supervolt', 'sealed'): 22500, ('supervolt', 'opened'): 22000,
    ('paradise', 'sealed'): 14300, ('paradise', 'opened'): 14000,
    ('f151', 'sealed'): 37000, ('f151', 'opened'): 36000,
    ('op18', 'sealed'): 6600,
    ('eb05', 'sealed'): 8200,
    ('op17', 'sealed'): 8600,
    ('op16', 'sealed'): 7200,
    ('eb04', 'sealed'): 12600,
    ('eb03', 'sealed'): 10900,
    ('prb02', 'sealed'): 8700,
    ('eb02', 'sealed'): 20100,
    ('prb01', 'sealed'): 17600,
    ('eb01', 'sealed'): 18500,
    ('op05', 'sealed'): 33000,
    ('op01', 'sealed'): 27800,
}
expo_psa = {
    ('ピカチュウ', '#173/165'): 10400,
    ('ヒトカゲ', '#168/165'): 10200,
    ('リザードン', '#187/184'): 8800,
    ('メガゲンガーex', '#230/193'): 5300,
    ('グレイシアVSTAR', '#217/172'): 10100,
    ('ルカリオVSTAR', '#226/172'): 8000,
    ('ニャースex', '#114/080'): 9100,
    ('メガフシギバナex', '#087/063'): 8500,
    ('カメックスex', '#202/165'): 24600,
    ('フシギバナex', '#200/165'): 21500,
    ('ミュウex', '#208/165'): 17900,
    ('リザードンVSTAR', '#212/172'): 20700,
    ('ミュウツーVSTAR', '#221/172'): 21400,
    ('ミミッキュV', '#233/184'): 20800,
    ('ブラッキーVMAX', '#245/184'): 21500,
    ('ピカチュウex', '#236/187'): 17800,
    ('リーリエのピッピex', '#126/100'): 27100,
    ('ピカチュウex', '#234/193'): 32800,
    ('ピカチュウex', '#136/106'): 33100,
    ('ピカチュウVMAX', '#279/184'): 33900,
    ('ゲッコウガex', '#090/066'): 38600,
    ('ギラティナVSTAR', '#261/172'): 39500,
    ('シロナのガブリアスex', '#087/063'): 43700,
    ('ピカチュウVMAX', '#223/184'): 35100,
    ('ヒビキのホウオウex', '#086/063'): 31500,
}

# ============ おたちゅう（実HTMLの<table>行） ============
def _strip(s):
    s = re.sub(r'<span class="screen-reader-text">.*?</span>', '', s, flags=re.S)
    s = re.sub(r'<small[^>]*>.*?</small>', '', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    return htmlmod.unescape(s).strip()


def ot_pk_rows():
    t = (WORK / 'ot.html').read_text(encoding='utf-8')
    out = {}
    for tr in re.findall(r'<tr class="row-\d+">(.*?)</tr>', t, re.S):
        name = re.search(r'<td class="column-2">(.*?)</td>', tr, re.S)
        price = re.search(r'<td class="column-3">\s*¥?([\d,]+)', tr)
        date = re.search(r'<td class="column-4">\s*(\d+/\d+)', tr)
        if name and price:
            out[_strip(name.group(1))] = (int(price.group(1).replace(',', '')), date.group(1) if date else '')
    return out


def ot_op_rows():
    t = (WORK / 'ot_op.html').read_text(encoding='utf-8')
    out = {}
    for tr in re.findall(r'<tr class="row-\d+">(.*?)</tr>', t, re.S):
        name = re.search(r'<td class="column-2">(.*?)</td>', tr, re.S)
        price = re.search(r'<td class="column-3">\s*¥?([\d,]+)', tr)
        date = re.search(r'<td class="column-4">\s*(\d+/\d+)', tr)
        if name and price:
            out[_strip(name.group(1))] = (int(price.group(1).replace(',', '')), date.group(1) if date else '')
    return out


def ot_psa_rows():
    t = (WORK / 'ot_psa.html').read_text(encoding='utf-8')
    out = []
    for tr in re.findall(r'<tr class="row-\d+">(.*?)</tr>', t, re.S):
        c1 = re.search(r'<td class="column-1">(.*?)</td>', tr, re.S)
        price = re.search(r'<td class="column-2">\s*¥([\d,]+)', tr)
        date = re.search(r'<td class="column-3">\s*(\d+/\d+)', tr)
        if not (c1 and price):
            continue
        raw1 = c1.group(1)
        code_m = re.search(r'<small[^>]*>(.*?)</small>', raw1, re.S)
        code = _strip(code_m.group(1)) if code_m else ''
        out.append((_strip(raw1), code, int(price.group(1).replace(',', '')),
                    date.group(1) if date else ''))
    return out


OT_PK_MAP = {
    'ハドウシーカー': ('hadou', 'sealed'), 'ハドウシーカー(シュリンクなし)': ('hadou', 'opened'),
    '30th CELEBRATION': ('30th', 'sealed'), '30th CELEBRATION(シュリンクなし)': ('30th', 'opened'),
    'ストームエメラルダ': ('stormemerald', 'sealed'), 'ストームエメラルダ(シュリンクなし)': ('stormemerald', 'opened'),
    'アビスアイ': ('abysseye', 'sealed'), 'アビスアイ(シュリンクなし)': ('abysseye', 'opened'),
    'ニンジャスピナー': ('ninjaspinner', 'sealed'), 'ニンジャスピナー(シュリンクなし)': ('ninjaspinner', 'opened'),
    'ムニキスゼロ': ('munikis', 'sealed'), 'ムニキスゼロ(シュリンクなし)': ('munikis', 'opened'),
    'MEGAドリームex': ('megadream', 'sealed'), 'MEGAドリームex(シュリンクなし)': ('megadream', 'opened'),
    'インフェルノX': ('infernox', 'sealed'), 'インフェルノX(シュリンクなし)': ('infernox', 'opened'),
    'メガブレイブ': ('megabrave', 'sealed'), 'メガブレイブ(シュリンクなし)': ('megabrave', 'opened'),
    'メガシンフォニア': ('megasymphonia', 'sealed'), 'メガシンフォニア(シュリンクなし)': ('megasymphonia', 'opened'),
    'ブラックボルト': ('blackbolt', 'sealed'), 'ブラックボルト(シュリンクなし)': ('blackbolt', 'opened'),
    'ホワイトフレア': ('whiteflare', 'sealed'), 'ホワイトフレア(シュリンクなし)': ('whiteflare', 'opened'),
    'ロケット団の栄光': ('rocket', 'sealed'), 'ロケット団の栄光(シュリンクなし)': ('rocket', 'opened'),
    '熱風のアリーナ': ('heatwave', 'sealed'), '熱風のアリーナ(シュリンクなし)': ('heatwave', 'opened'),
    'テラスタルフェスex': ('terastal', 'sealed'), 'テラスタルフェスex(シュリンクなし)': ('terastal', 'opened'),
    '超電ブレイカー': ('supervolt', 'sealed'), '超電ブレイカー(シュリンクなし)': ('supervolt', 'opened'),
    '楽園ドラゴーナ': ('paradise', 'sealed'), '楽園ドラゴーナ(シュリンクなし)': ('paradise', 'opened'),
    '151': ('f151', 'sealed'), '151(シュリンクなし)': ('f151', 'opened'),
}
OT_OP_MAP = {
    '神の支配': 'op18', '世界最強の戦士': 'op17', '決戦の刻': 'op16', '新時代の主役': 'op05',
    'ROMANCE DAWN': 'op01', 'Heroines Edition vol.2': 'eb05', 'EGGHEAD CRISIS': 'eb04',
    'Heroines Edition': 'eb03', 'Anime 25th Collection': 'eb02', 'メモリアルコレクション': 'eb01',
    'THE BEST vol.2': 'prb02', 'THE BEST': 'prb01',
}

pk_rows = ot_pk_rows()
op_rows = ot_op_rows()
psa_rows = ot_psa_rows()
ot_boxes = {}
for nm, (bid, cond) in OT_PK_MAP.items():
    if nm not in pk_rows:
        raise SystemExit('otachu pk row missing: ' + nm)
    ot_boxes[(bid, cond)] = pk_rows[nm][0]
for nm, bid in OT_OP_MAP.items():
    if nm not in op_rows:
        raise SystemExit('otachu op row missing: ' + nm)
    ot_boxes[(bid, 'sealed')] = op_rows[nm][0]


def _num(code):
    return code.split()[-1].split('/')[0]


ot_psa = {}
ot_psa_date = {}
for c in d['psaCards']:
    if not any(o['storeId'] == 'otachu' for o in c['offers']):
        continue
    first = _num(c['code'].lstrip('#'))
    cand = [r for r in psa_rows if _num(r[1]) == first and r[0] == c['name']]
    if len(cand) != 1:
        raise SystemExit(f'otachu psa match {c["id"]} {c["name"]} {c["code"]}: {len(cand)}')
    ot_psa[c['id']] = cand[0][2]
    ot_psa_date[c['id']] = cand[0][3]

# ============ ブルロケ ============
BR_IDS = {
    ('30th', 'sealed'): 1274, ('30th', 'opened'): 1275, ('stormemerald', 'sealed'): 1209,
    ('stormemerald', 'opened'): 1276, ('abysseye', 'sealed'): 87, ('abysseye', 'opened'): 125,
    ('munikis', 'sealed'): 83, ('munikis', 'opened'): 123, ('megadream', 'sealed'): 82,
    ('megadream', 'opened'): 122, ('megabrave', 'sealed'): 80, ('megabrave', 'opened'): 120,
    ('megasymphonia', 'sealed'): 79, ('megasymphonia', 'opened'): 119, ('blackbolt', 'opened'): 118,
    ('whiteflare', 'opened'): 117, ('rocket', 'opened'): 114, ('heatwave', 'sealed'): 73,
    ('heatwave', 'opened'): 113, ('terastal', 'sealed'): 71, ('terastal', 'opened'): 111,
    ('supervolt', 'sealed'): 70, ('supervolt', 'opened'): 110, ('paradise', 'sealed'): 69,
    ('paradise', 'opened'): 109, ('f151', 'opened'): 97, ('f151', 'sealed'): 57,
    ('eb04', 'sealed'): 236, ('eb03', 'sealed'): 229, ('prb02', 'sealed'): 231,
    ('eb02', 'sealed'): 228, ('prb01', 'sealed'): 230, ('eb01', 'sealed'): 227,
    ('op05', 'sealed'): 217, ('op01', 'sealed'): 213, ('rocket', 'sealed'): 74,
    ('whiteflare', 'sealed'): 77, ('blackbolt', 'sealed'): 78,
}
br_products = {int(k): v for k, v in json.loads((WORK / 'br_products.json').read_text(encoding='utf-8')).items()}
br_boxes = {}
for (bid, cond), pid in BR_IDS.items():
    if pid not in br_products:
        raise SystemExit(f'bluerocket missing {pid}')
    br_boxes[(bid, cond)] = br_products[pid][1]

# ============ 反映 ============
store_names = {s['id']: s['short'] for s in d['stores']}
changes = []


def apply_box(bid, cond, price, store, asOf, note):
    b = next(x for x in d['boxes'] if x['id'] == bid)
    cur = next((o for o in b['offers'] if o['storeId'] == store and (o.get('cond') or 'sealed') == cond), None)
    if cur is None:
        raise SystemExit(f'{store} offer missing: {bid} {cond}')
    if cur['price'] != price:
        changes.append([store, 'box', b['name'], cond, cur['price'], price])
    cur['price'] = price
    cur['asOf'] = asOf
    cur['source'] = 'actual'
    cur['sourceUrl'] = {'shinsoku': U_SK, 'expo': U_EX, 'otachu': U_OT, 'bluerocket': U_BR}[store]
    cur['note'] = note


def apply_psa(cid, price, store, asOf, note):
    c = next(x for x in d['psaCards'] if x['id'] == cid)
    cur = next((o for o in c['offers'] if o['storeId'] == store), None)
    if cur is None:
        raise SystemExit(f'{store} psa offer missing: {cid}')
    if cur['price'] != price:
        changes.append([store, 'psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', cur['price'], price])
    cur['price'] = price
    cur['asOf'] = asOf
    cur['source'] = 'actual'
    cur['sourceUrl'] = {'shinsoku': U_SK, 'expo': U_EX, 'otachu': U_OT_PSA}[store]
    cur['note'] = note


# シンソク BOX
for b in d['boxes']:
    if b['id'] in sk_boxes:
        apply_box(b['id'], 'sealed', sk_boxes[b['id']], 'shinsoku', TODAY, NOTE_SK)
# シンソク PSA
for c in d['psaCards']:
    if c['id'] in sk_psa:
        price, model = sk_psa[c['id']]
        apply_psa(c['id'], price, 'shinsoku', TODAY, NOTE_SK_PSA.format(model=model))

# 買取EXPO BOX / PSA
for (bid, cond), price in expo_boxes.items():
    apply_box(bid, cond, price, 'expo', TODAY, NOTE_EX)
for c in d['psaCards']:
    k = (c['name'], c.get('code'))
    if k in expo_psa:
        apply_psa(c['id'], expo_psa[k], 'expo', TODAY, NOTE_EX_PSA)

# おたちゅう BOX / PSA
for (bid, cond), price in ot_boxes.items():
    is_op = bid in set(OT_OP_MAP.values())
    apply_box(bid, cond, price, 'otachu', '2026-12-09' if is_op else '2026-12-11',
              NOTE_OT_OP if is_op else NOTE_OT_PK)
for cid, price in ot_psa.items():
    rdate = ot_psa_date[cid]
    mm, dd = rdate.split('/')
    note = f'おたちゅう。秋葉原5号店 PSA10買取表（行更新 {rdate}・全国宅配買取／12/12 04:16再取得）'
    apply_psa(cid, price, 'otachu', f'2026-{int(mm):02d}-{int(dd):02d}', note)

# ブルロケ BOX
for (bid, cond), price in br_boxes.items():
    apply_box(bid, cond, price, 'bluerocket', TODAY, NOTE_BR)


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price'], len(offs), len([x for x in offs if x['price'] == o['price']])))
    return out


def psa_ranks(doc, name, code):
    card = next(c for c in doc['psaCards'] if c['name'] == name and c.get('code') == code)
    offs = [o for o in card['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price'], len(offs), len([x for x in offs if x['price'] == o['price']])))
    return out


print('=== changes ===')
for ch in changes:
    print(ch)
print('total', len(changes))

print('\n=== BOX rank moves ===')
for store, kind, name, cond, old, new in changes:
    if kind != 'box':
        continue
    bid = next(b['id'] for b in d['boxes'] if b['name'] == name)
    ob = ranks(before, bid, cond).get(store)
    nb = ranks(d, bid, cond).get(store)
    item = next(b for b in d['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    top = [(store_names[o['storeId']], o['price']) for o in offs[:4]]
    print(f'{store} {name} {cond}: {old}->{new} rank {ob} -> {nb} /{nb[2]} top {top}')

print('\n=== PSA rank moves ===')
for store, kind, name, cond, old, new in changes:
    if kind != 'psa':
        continue
    nm, code = name.rsplit(' ', 1)
    ob = psa_ranks(before, nm, code).get(store)
    nb = psa_ranks(d, nm, code).get(store)
    print(f'{store} {name}: {old}->{new} rank {ob} -> {nb}')

NOTICE = {
    'id': 'notice-1212-0410-web',
    'date': '12/12 04:10',
    'shop': 'シンソク／買取EXPO／おたちゅう。／ブルロケ',
    'storeId': '',
    'game': '',
    'title': ('Web組4店 12/12 04:10：シンソク メガブレイブ7,900で単独1位・OP-17 8,100、'
              'EXPO ギラティナVSTAR 35,000→39,500で1位、おたちゅう PSA10が17件値下げ（メガゲンガーex 5,500→3,000）、'
              'ブルロケ BOX10件値上がりでホワイトフレア18,300（13位→9位）'),
    'body': (
        '4:09のWeb組10分監視で4店（シンソク・買取EXPO・おたちゅう。・ブルロケ）の変更を検知し、それぞれ公式ページで取り直しました。'
        '【シンソク】/api/items でポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件を全件取得し、'
        '変動した20件は商品ページ（/yuso-kaitori/items/{id}）の買取価格表示で一致を確認（OP-18・OP-17は一覧ページの¥表示）。'
        'BOXは8件変動で、メガブレイブが7,800→7,900円で買取ひよこを抜いて単独1位、OP-17 世界最強の戦士が7,700→8,100円（12店中4位、1位EXPO大須・サムライ8,600円）で値上がり、'
        '30th CELEBRATION 18,700→18,800円（2位タイ、1位買取ひよこ19,100円）、ニンジャスピナー6,600→6,700円（4位→3位タイ）、'
        'ムニキスゼロ7,200→7,300円（2位のまま、1位フルアヘッド8,000円）。'
        '値下がりはストームエメラルダ7,100→7,000円（2位タイ→4位）、メガドリームex 11,000→10,800円（2位タイ→5位、1位買取ひよこ11,100円）、'
        'OP-18 神の支配6,000→6,100円（9位→8位、14店中）です。'
        'PSA10は19枚中12枚が変動し、アセロラ#056 1,380,000→1,390,000円、リーリエ#119 2,080,000→2,150,000円（5位→4位）、'
        'マオ#055 126,000→127,000円（5位→4位）、ルチア#104 216,000→214,000円（7位→6位）、エリカのおもてなし#107 40,400→40,000円（6位→5位）、'
        'スイレン#118 194,000→193,000円、エリカのおもてなし#190 162,000→157,000円、リーリエ#066 1,060,000→1,040,000円（7位→8位）、'
        'アローラの仲間たち#401 473,000→461,000円、ルザミーネ#120 372,000→369,000円、ルザミーネ#055 239,000→237,000円、'
        'かんこうきゃく#192 222,000→218,000円（5位→7位）でした。'
        '【買取EXPO】買取価格一覧（最終更新2026-12-12 04:14 JST・全1,047商品／ポケカ287・ワンピ90・PSA 543）を'
        'ブラウザで表示した実DOMで再照合しました。掲載30BOX（シュリンク有無）・ワンピBOX12種・PSA10の型番一致25枚が対象です。'
        '30th CELEBRATIONのシュリンクなしが16,700→17,100円（3位→2位、1位買取ひよこ17,200円）、'
        'OP-18 神の支配が7,000→6,600円（2位タイ→3位タイ、1位買取ひよこ7,300円・2位買取番長7,000円）、'
        'PSA10はギラティナVSTAR#261/172が35,000→39,500円で4店中1位に上がったほか、ミミッキュV#233/184 20,000→20,800円、'
        'ゲッコウガex#090/066 38,200→38,600円、ルカリオVSTAR#226/172 7,800→8,000円、ヒトカゲ#168/165 10,300→10,200円です。'
        '他のポケカBOX28種・ワンピBOX11種・PSA10 20枚は据え置き。4:14時点の受付状況は大須店・天白店・郵送とも受付停止中（大須店13:00開店前）です。'
        '【おたちゅう。】ポケカBOX買取表（2026年12月11日・全378行）のシュリンク有無36件と、ワンピBOX買取表（12/09・行12/02）12種はすべて据え置きでした。'
        '一方PSA10買取表（2026年12月9日）は41枚中17枚が変動していて、SM世代のSRトレーナーが総じて値下がり（マオ#055 140,000→120,000円、'
        'エリカのおもてなし#190 160,000→140,000円／#107 50,000→30,000円、ルザミーネ#120 360,000→320,000円／#055 210,000→170,000円、'
        'ルチア#104 220,000→180,000円、かんこうきゃく#192 200,000→180,000円、スイレン#118 170,000→160,000円）となり、'
        'リーリエ#119だけ1,200,000→1,300,000円へ上がりました。新弾側もメガゲンガーex#230/193 5,500→3,000円（1位タイ→3位）、'
        'メガリザードンXex#223/193 8,000→5,500円、ピカチュウex#234/193 30,000→22,000円（2位→4位）、ニャースex#114/080 8,000→6,000円、'
        'メガフシギバナex#087/063 6,000→5,500円、ミミッキュV#233/184 18,000→17,000円、ピカチュウVMAX#279/184 30,000→28,000円、'
        'リーリエの決心#091/063 30,000→26,000円と下がっています。'
        '【ブルロケ】/products 1〜10ページ（182商品）の「買取金額（税込）」を全件読み、掲載38SKUを照合しました。10件すべて値上がりで、'
        'ホワイトフレア有18,000→18,300円（13位→9位）、ブラックボルト有19,300→19,400円（9位→8位）、ロケット団の栄光有18,100→18,200円（9位タイ）、'
        '30th CELEBRATION有18,500→18,800円（5位→3位タイ）、ストームエメラルダ有7,000→7,100円（4位→3位タイ）、メガブレイブ有7,700→7,800円・無7,200→7,300円、'
        'ムニキスゼロ有7,100→7,200円（3位のまま）、熱風のアリーナ有16,100→16,200円、アビスアイ無6,500→6,600円（11店中1位のまま）です。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('Web組10分監視 2026-12-12 04:10 JST 検知分：シンソク 郵送買取価格一覧（/api/items でポケカBOX192・ワンピBOX25・HEROINES 1・PSA10 790を全件取得し、'
     '変動20件は商品ページの買取価格表示で一致確認。BOX8件＝メガブレイブ7,900で単独1位・OP-17 8,100・30th 18,800・'
     'ストームエメラルダ7,000・メガドリームex 10,800・ニンジャスピナー6,700・ムニキスゼロ7,300・OP-18 6,100／'
     'PSA10 12枚＝リーリエ#119 2,150,000・アセロラ#056 1,390,000など）／https://shinsoku-tcg.com/yuso-kaitori'),
    ('買取EXPO 公式 買取価格一覧 2026-12-12 04:14 JST（最終更新2026-12-12 04:14・全1,047商品＝ポケカ287・ワンピ90・PSA 543。'
     'ブラウザで表示した実DOMの「シュリンクあり／なし」「未開封BOX」「PSA10」価格から掲載30BOX・ワンピBOX12種・PSA10の型番一致25枚を1件ずつ照合。'
     '30thシュリンクなし17,100・OP-18 6,600・ギラティナVSTAR#261/172 39,500でPSA10 4店中1位。4:14時点は大須・天白・郵送とも受付停止中／'
     'https://kaitori-expo.com/expo-build/cms/buyback/）'),
    ('おたちゅう。秋葉原5号店 買取表 2026-12-12 04:15〜04:16再取得（ポケカBOX 2026年12月11日・全378行のシュリンク有無36件／'
     'ワンピBOX 2026年12月9日・行12/02の12種／PSA10買取表 2026年12月9日の41枚。PSA10は17枚変動＝メガゲンガーex#230/193 3,000・'
     'ピカチュウex#234/193 22,000・リーリエ#119 1,300,000など）／https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/'),
    ('ブルロケ秋葉原 公式商品ページ 2026-12-12 04:16再取得（/products 1〜10ページ182商品の「買取金額（税込）」を全件読み、'
     '掲載38SKUを照合。10件値上がり＝ホワイトフレア有18,300・ブラックボルト有19,400・ロケット団の栄光有18,200・'
     '30th有18,800・ストームエメラルダ有7,100・メガブレイブ有7,800/無7,300・ムニキスゼロ有7,200・熱風のアリーナ有16,200・アビスアイ無6,600／'
     'https://bluerocket-tcg.com/products）'),
]

STORE_NOTES = {
    'shinsoku': ('12/12 04:10のWeb組監視で検知し、/api/items の全件（ポケカBOX192・ワンピBOX25・HEROINES 1・PSA10 790）を再取得。'
                 'BOX8件・PSA10 12枚が変動（メガブレイブ7,900で単独1位、OP-17 8,100、リーリエ#119 2,150,000）。'),
    'expo': ('12/12 04:14更新の買取価格一覧（全1,047商品）で再照合。30thシュリンクなし17,100・OP-18 6,600・PSA10 ギラティナVSTAR#261/172 39,500（1位）。'),
    'otachu': ('12/12 04:15再取得。BOXは据え置き、PSA10買取表（12/09）が41枚中17枚変動（メガゲンガーex#230/193 3,000、ピカチュウex#234/193 22,000など）。'),
    'bluerocket': ('12/12 04:16再取得（182商品・掲載38SKU）。10件値上がり（ホワイトフレア有18,300、ブラックボルト有19,400、30th有18,800など）。'),
}
for s in d['stores']:
    if s['id'] in STORE_NOTES:
        s['lastChecked'] = TODAY
        s['note'] = s.get('note', '').rstrip() + ' ' + STORE_NOTES[s['id']]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
