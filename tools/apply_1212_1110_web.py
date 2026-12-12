# -*- coding: utf-8 -*-
"""2026-12-12 11:10枠: Web組10分監視（11:09検知）の3店舗（シンソク・おたちゅう・買取ルデヤ）を実ページで取り直して反映。

取得（2026-12-12 11:10〜11:15 JST）:
  シンソク   /api/items（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件）
             変動はワンピBOX2件（OP-17 8,100→8,300 / OP-16 7,100→7,200）。
             /yuso-kaitori/onepiece の一覧カードの ¥表示（¥8,300 / ¥7,200）と postal_purchase_price_s で一致確認。
  おたちゅう https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/（2026年12月11日・全388行）
             /onepiecscardgame-box/（12/9）・/psa-pokemon-cards/（12/9）
             変動はポケカBOX1件（30th CELEBRATION シュリンク有 15,000→18,000・行更新12/12）。
  買取ルデヤ https://kaitori-rudeya.com/category/detail/114（ポケカ・2026年12月12日 11時11分現在）
             /category/detail/224（ワンピ）
             変動はBOX3件（30th 12,800→14,500 / EB-05 5,800→6,000 / EB-02 20,700→20,200）。
"""
import ast
import datetime
import html as htmlmod
import json
import pathlib
import re
import sys

DRY = '--dry' in sys.argv

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work')
SKW = WORK / 'shinsoku-1212-1110'
WEB = WORK / 'web1212-1110'
TODAY = '2026-12-12'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_OT = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
U_OT_OP = 'https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/'
U_OT_PSA = 'https://otachu-akiba.com/1gocard/buying_price/psa-pokemon-cards/'
U_RD = 'https://kaitori-rudeya.com/category/detail/114'
U_RD_OP = 'https://kaitori-rudeya.com/category/detail/224'

NOTE_SK = ('シンソク 12/12 11:10 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・'
           'HEROINES PRECIOUS・PSA10 19枚を全件照合）')
NOTE_SK_PSA = ('シンソク 12/12 11:10 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
               '（型番 {model}）')
NOTE_OT_PK = ('おたちゅう。ポケカBOX買取表（2026年12月11日・全388行／12/12 11:12再取得・'
              'シュリンク有無36件を実HTMLと突合）')
NOTE_OT_OP = 'おたちゅう。ワンピBOX買取表（12/09更新・行12/02／12/12 11:13再取得）'
NOTE_RD_PK = ('買取ルデヤ ポケカ買取価格表（2026年12月12日 11時11分現在／12/12 11:14再取得・'
              'BOX18種を照合）')
NOTE_RD_OP = ('買取ルデヤ ワンピース買取価格表（2026年12月12日 11時11分現在／12/12 11:14再取得・'
              'BOX12種を照合）')

# ============ シンソク ============
API = json.loads((SKW / 'api_all.json').read_text(encoding='utf-8'))
_tree = ast.parse((BASE / 'tools' / 'apply_1210_1100_shinsoku.py').read_text(encoding='utf-8'))
_maps = {}
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and getattr(_n.targets[0], 'id', '') in ('BOXMAP', 'PSAMAP'):
        _maps[_n.targets[0].id] = ast.literal_eval(_n.value)
BOXMAP, PSAMAP = _maps['BOXMAP'], _maps['PSAMAP']

sk_box_items = {}
for it in API['ポケモン_BOX'] + API['ワンピース_BOX'] + API['HEROINES']:
    sk_box_items.setdefault(it['name'], []).append(it)

sk_boxes = {}
for bid, model in BOXMAP.items():
    vals = {x['postal_purchase_price_s'] for x in sk_box_items[model]}
    if len(vals) != 1 or None in vals:
        raise SystemExit(f'shinsoku ambiguous {bid} {model} {vals}')
    sk_boxes[bid] = int(vals.pop())

sk_psa = {}
for cid, (model, nm, rar) in PSAMAP.items():
    cand = [i for i in API['ポケモン_PSA'] if str(i.get('modelno')) == model and i['name'] == nm
            and (rar is None or (i.get('rarity') or '') == rar)
            and 'psa10' in [t['slug'] for t in i.get('tags', [])]]
    if len(cand) != 1 or cand[0].get('postal_purchase_price_s') is None:
        raise SystemExit(f'shinsoku psa {cid} {model} {nm}: {len(cand)}')
    sk_psa[cid] = (int(cand[0]['postal_purchase_price_s']), model)

# ============ おたちゅう ============
def _strip(s):
    s = re.sub(r'<span class="screen-reader-text">.*?</span>', '', s, flags=re.S)
    s = re.sub(r'<small[^>]*>.*?</small>', '', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    return htmlmod.unescape(s).strip()


def ot_rows(fname, colname='column-2', pricecol='column-3', datecol='column-4'):
    t = (WEB / fname).read_text(encoding='utf-8')
    out = {}
    for tr in re.findall(r'<tr class="row-\d+">(.*?)</tr>', t, re.S):
        name = re.search(rf'<td class="{colname}">(.*?)</td>', tr, re.S)
        price = re.search(rf'<td class="{pricecol}">\s*¥?([\d,]+)', tr)
        date = re.search(rf'<td class="{datecol}">\s*(\d+/\d+)', tr)
        if name and price:
            out[_strip(name.group(1))] = (int(price.group(1).replace(',', '')),
                                          date.group(1) if date else '')
    return out


def ot_psa_rows():
    t = (WEB / 'otachu_psa.html').read_text(encoding='utf-8')
    out = []
    for tr in re.findall(r'<tr class="row-\d+">(.*?)</tr>', t, re.S):
        c1 = re.search(r'<td class="column-1">(.*?)</td>', tr, re.S)
        price = re.search(r'<td class="column-2">\s*¥([\d,]+)', tr)
        date = re.search(r'<td class="column-3">\s*(\d+/\d+)', tr)
        if not (c1 and price):
            continue
        raw1 = c1.group(1)
        code_m = re.search(r'<small[^>]*>(.*?)</small>', raw1, re.S)
        out.append((_strip(raw1), _strip(code_m.group(1)) if code_m else '',
                    int(price.group(1).replace(',', '')), date.group(1) if date else ''))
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

pk_rows = ot_rows('otachu.html')
op_rows = ot_rows('otachu_op.html')
psa_rows = ot_psa_rows()

ot_boxes = {}
ot_rowdate = {}
for nm, (bid, cond) in OT_PK_MAP.items():
    if nm not in pk_rows:
        raise SystemExit('otachu pk row missing: ' + nm)
    ot_boxes[(bid, cond)] = pk_rows[nm][0]
    ot_rowdate[(bid, cond)] = pk_rows[nm][1]
for nm, bid in OT_OP_MAP.items():
    if nm not in op_rows:
        raise SystemExit('otachu op row missing: ' + nm)
    ot_boxes[(bid, 'sealed')] = op_rows[nm][0]
    ot_rowdate[(bid, 'sealed')] = op_rows[nm][1]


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

# ============ 買取ルデヤ ============
def rd_cards(fname):
    t = (WEB / fname).read_text(encoding='utf-8')
    out = []
    for c in re.findall(r'<article class="pgrid-card"[^>]*>(.*?)</article>', t, re.S):
        nm = re.search(r'class="product-card-name-link"[^>]*>(.*?)</a>', c, re.S)
        pr = re.search(r'class="product-card-price-value">([\d,]+)<span class="unit">円</span>', c)
        if nm and pr:
            out.append((htmlmod.unescape(re.sub(r'<[^>]+>', '', nm.group(1))).strip(),
                        int(pr.group(1).replace(',', ''))))
    return out


RD_PK = {'hadou': '[M7]', '30th': '[M6a]', 'stormemerald': '[M6]', 'abysseye': '[M5]',
         'ninjaspinner': '[M4]', 'munikis': '[M3]', 'megadream': '[M2a]', 'infernox': '[M2]',
         'megabrave': '[M1L]', 'megasymphonia': '[M1S]', 'blackbolt': '[SV11B]',
         'whiteflare': '[SV11W]', 'rocket': '[SV10]', 'heatwave': '[SV9a]', 'terastal': '[SV8a]',
         'supervolt': '[SV8]', 'paradise': '[SV7a]', 'f151': '[SV2a]'}
RD_OP = {'op18': 'OP-18 [BOX]', 'eb05': 'EB-05 [BOX]', 'op17': 'OP-17 [BOX]', 'op16': 'OP-16 [BOX]',
         'eb04': 'EB-04 [BOX]', 'eb03': 'EB-03 [BOX]', 'eb02': 'EB-02 [BOX]', 'eb01': 'EB-01 [BOX]',
         'prb02': 'PRB-02 [BOX]', 'prb01': 'PRB-01 [BOX]', 'op05': 'OP-05 [BOX]', 'op01': 'OP-01 [BOX]'}

rd_pk_cards = rd_cards('rudeya114.html')
rd_op_cards = rd_cards('rudeya224.html')
rd_boxes = {}
for bid, suffix in RD_PK.items():
    vals = {p for n, p in rd_pk_cards if n.endswith(suffix)}
    if len(vals) != 1:
        raise SystemExit(f'rudeya pk {bid} {suffix}: {vals}')
    rd_boxes[(bid, 'sealed')] = vals.pop()
for bid, suffix in RD_OP.items():
    vals = {p for n, p in rd_op_cards if n.endswith(suffix)}
    if len(vals) != 1:
        raise SystemExit(f'rudeya op {bid} {suffix}: {vals}')
    rd_boxes[(bid, 'sealed')] = vals.pop()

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
    cur['sourceUrl'] = {'shinsoku': U_SK, 'otachu': U_OT if bid not in OT_OP_MAP.values() else U_OT_OP,
                        'rudeya': U_RD if bid not in RD_OP else U_RD_OP}[store]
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
    cur['sourceUrl'] = U_SK if store == 'shinsoku' else U_OT_PSA
    cur['note'] = note


for b in d['boxes']:
    if b['id'] in sk_boxes:
        apply_box(b['id'], 'sealed', sk_boxes[b['id']], 'shinsoku', TODAY, NOTE_SK)
for c in d['psaCards']:
    if c['id'] in sk_psa:
        price, model = sk_psa[c['id']]
        apply_psa(c['id'], price, 'shinsoku', TODAY, NOTE_SK_PSA.format(model=model))

for (bid, cond), price in ot_boxes.items():
    is_op = bid in set(OT_OP_MAP.values())
    rdate = ot_rowdate[(bid, cond)]
    if is_op:
        asof, note = '2026-12-09', NOTE_OT_OP
    elif rdate == '12/12':
        asof, note = TODAY, NOTE_OT_PK
    else:
        asof, note = '2026-12-11', NOTE_OT_PK
    apply_box(bid, cond, price, 'otachu', asof, note)
for cid, price in ot_psa.items():
    rdate = ot_psa_date[cid]
    mm, dd = rdate.split('/')
    note = f'おたちゅう。秋葉原5号店 PSA10買取表（行更新 {rdate}・全国宅配買取／12/12 11:13再取得）'
    apply_psa(cid, price, 'otachu', f'2026-{int(mm):02d}-{int(dd):02d}', note)

for (bid, cond), price in rd_boxes.items():
    is_op = bid in RD_OP
    apply_box(bid, cond, price, 'rudeya', TODAY, NOTE_RD_OP if is_op else NOTE_RD_PK)


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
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
    top = [(store_names[o['storeId']], o['price']) for o in offs[:5]]
    print(f'{store} {name} {cond}: {old}->{new} rank {ob} -> {nb} /{nb[2]} top {top}')

NOTICE = {
    'id': 'notice-1212-1110-web',
    'date': '12/12 11:10',
    'shop': 'シンソク／おたちゅう。／買取ルデヤ',
    'storeId': '',
    'game': '',
    'title': ('Web組3店 12/12 11:10：シンソク OP-17 8,100→8,300・OP-16 7,100→7,200（7位→5位タイ）、'
              'おたちゅう 30th 15,000→18,000（18位→7位）、'
              '買取ルデヤ 30th 12,800→14,500・EB-05 5,800→6,000・EB-02 20,700→20,200'),
    'body': (
        '11:09のWeb組10分監視でシンソク・おたちゅう。・買取ルデヤの変更を検知し、各公式ページで取り直しました（11:10〜11:15）。'
        '【シンソク】/api/items でポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件を全件取得し、'
        'ハナトレ掲載の31BOX（ポケカ18・ワンピ12・HEROINES）とPSA10 19枚を1件ずつ突合しました。'
        '動いたのはワンピBOX2件で、OP-17 世界最強の戦士が8,100→8,300円（12店中4位のまま／1位EXPO大須・サムライ8,600、3位買取ひよこ8,400）、'
        'OP-16 決戦の刻が7,100→7,200円（7位→5位タイ、7,200円でEXPO大須・サムライ・トレカバンクと4店タイ／1位買取ひよこ8,000円）です。'
        '一覧ページ（/yuso-kaitori/onepiece）の¥8,300・¥7,200表示と状態S価格の両方で一致を確認しています。'
        'ポケカBOX18種・ワンピBOXの他10種・HEROINES PRECIOUS（11,500円）・PSA10 19枚は据え置きでした。'
        '【おたちゅう。】ポケカBOX買取表（2026年12月11日・全388行）のシュリンク有無36件を実HTMLと突合しました。'
        '30th CELEBRATIONのシュリンク有が15,000→18,000円（行更新12/12・22店中18位→7位、1位買取ひよこ19,100円）と大きく上がり、'
        'シュリンクなし12,000円や他の35件は据え置きです。ワンピBOX12種（12/09更新・行12/02）とPSA10買取表41枚（行更新12/1〜12/9）も据え置きでした。'
        '【買取ルデヤ】ポケカ買取価格表（/category/detail/114・2026年12月12日 11時11分現在）の18種と、'
        'ワンピース買取価格表（/category/detail/224）の12種を照合しました。'
        '30th CELEBRATIONが12,800→14,500円（22店中22位→20位）、EB-05 Heroines Edition vol.2が5,800→6,000円'
        '（13店中12位タイ、6,000円でアムタフ大須・おたちゅうと3店タイ）で値上がり、'
        'EB-02 Anime 25th collectionが20,700→20,200円（15店中4位のまま、直下はEXPO大須・シンソク20,100円）で値下がりしました。'
        '他のポケカ15種・ワンピ10種は据え置きです。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-12 11:10〜11:12再取得（/api/items でポケカBOX192・ワンピBOX25・'
     'HEROINES 1・PSA10 790を全件取得し、掲載31BOX・PSA10 19枚と突合。収録内の変動はワンピBOX2件＝'
     'OP-17 世界最強の戦士 8,100→8,300・OP-16 決戦の刻 7,100→7,200。一覧の¥8,300・¥7,200表示と状態S価格で一致確認／'
     'https://shinsoku-tcg.com/yuso-kaitori）'),
    ('おたちゅう。秋葉原5号店 買取表 2026-12-12 11:12〜11:13再取得（ポケカBOX 2026年12月11日・全388行のシュリンク有無36件／'
     'ワンピBOX 2026年12月9日・行12/02の12種／PSA10買取表 2026年12月9日の41枚。変動はポケカBOX1件＝'
     '30th CELEBRATION シュリンク有 15,000→18,000（行更新12/12）／'
     'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/）'),
    ('買取ルデヤ 買取価格表 2026-12-12 11:14再取得（ポケカ /category/detail/114＝2026年12月12日 11時11分現在の18種、'
     'ワンピ /category/detail/224＝12種。変動3件＝30th 12,800→14,500・EB-05 5,800→6,000・EB-02 20,700→20,200／'
     'https://kaitori-rudeya.com/category/detail/114）'),
]

STORE_NOTES = {
    'shinsoku': ('12/12 11:10のWeb組監視で検知し、/api/items の全件（ポケカBOX192・ワンピBOX25・HEROINES 1・PSA10 790）を再取得。'
                 '収録内の変動はワンピBOX2件（OP-17 8,100→8,300・OP-16 7,100→7,200）。'),
    'otachu': ('12/12 11:12再取得。ポケカBOXは30th CELEBRATION シュリンク有 15,000→18,000のみ変動（行更新12/12）、'
               'ワンピBOX12種・PSA10 41枚は据え置き。'),
    'rudeya': ('12/12 11:14再取得（ポケカ18種・ワンピ12種）。30th 12,800→14,500、EB-05 5,800→6,000、EB-02 20,700→20,200の3件変動。'),
}
for s in d['stores']:
    if s['id'] in STORE_NOTES:
        s['lastChecked'] = TODAY
        s['note'] = s.get('note', '').rstrip() + ' ' + STORE_NOTES[s['id']]

if DRY:
    print('\n[dry-run] not written')
else:
    P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('\nupdatedAt', d['meta']['updatedAt'])
    print('notices', len(d['meta']['notices']), len(d['notices']))
