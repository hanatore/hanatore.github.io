# -*- coding: utf-8 -*-
"""2026-12-10 18:29枠: Web組10分監視の検知（買取EXPO）を実ページで取り直して反映。

取得（2026-12-10 18:30 JST・ブラウザでレンダリング後のDOM＝公式カタログのカード表示）:
  買取EXPO https://kaitori-expo.com/expo-build/cms/buyback/
  最終更新 2026-12-10 18:30 JST・全1,048商品（ポケカ287・ワンピ89・PSA 543）
  掲載30BOX（シュリンク有無）・ワンピBOX12種・PSA10の型番一致25枚を .series-card の
  「シュリンクあり／なし」「未開封BOX」「PSA10」表示から1件ずつ照合。

結果:
  BOX 値上がり 12件・値下がり 1件
  買取締切になった4件（ハドウシーカー有6,800/無6,000、ストームエメラルダ無5,800、
  PSA10 メガゲンガーex 230/193 4,900・メガフシギバナex 087/063 7,800）は比較から外す
  PSA10 は型番一致25枚のうち15枚が変動
※ PSA10の型番未記録10枚（12/06取得）は据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-10'
SLOT = '12/10 18:30'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_EX = 'https://kaitori-expo.com/expo-build/cms/buyback/'
NOTE_EX = '買取EXPO公式 買取価格一覧（2026-12-10 18:30 JST更新・大須店13:00-19:00）'
NOTE_EX_PSA = '買取EXPO公式 買取価格一覧 PSA10（2026-12-10 18:30 JST更新・型番一致）'

expo = {
    ('30th', 'sealed'): 18500, ('30th', 'opened'): 16700,
    ('stormemerald', 'sealed'): 6800,
    ('abysseye', 'sealed'): 6800, ('abysseye', 'opened'): 5800,
    ('ninjaspinner', 'sealed'): 6500, ('ninjaspinner', 'opened'): 5800,
    ('munikis', 'sealed'): 6000, ('munikis', 'opened'): 5700,
    ('megadream', 'sealed'): 10800, ('megadream', 'opened'): 9200,
    ('infernox', 'sealed'): 12800, ('infernox', 'opened'): 11000,
    ('megabrave', 'sealed'): 6700, ('megabrave', 'opened'): 6300,
    ('megasymphonia', 'sealed'): 6300, ('megasymphonia', 'opened'): 5800,
    ('blackbolt', 'sealed'): 19000, ('blackbolt', 'opened'): 18000,
    ('whiteflare', 'sealed'): 17500, ('whiteflare', 'opened'): 16500,
    ('rocket', 'sealed'): 17500, ('rocket', 'opened'): 16500,
    ('heatwave', 'sealed'): 15500, ('heatwave', 'opened'): 15100,
    ('terastal', 'sealed'): 14500, ('terastal', 'opened'): 14200,
    ('supervolt', 'sealed'): 22000, ('supervolt', 'opened'): 21500,
    ('paradise', 'sealed'): 14300, ('paradise', 'opened'): 14000,
    ('f151', 'sealed'): 37000, ('f151', 'opened'): 36000,
    ('op18', 'sealed'): 7000,
    ('eb05', 'sealed'): 8200,
    ('op17', 'sealed'): 8400,
    ('op16', 'sealed'): 7100,
    ('eb04', 'sealed'): 12600,
    ('eb03', 'sealed'): 10900,
    ('prb02', 'sealed'): 8700,
    ('eb02', 'sealed'): 20100,
    ('prb01', 'sealed'): 17600,
    ('eb01', 'sealed'): 18500,
    ('op05', 'sealed'): 33000,
    ('op01', 'sealed'): 27800,
}

# 買取締切（受付停止）で比較から外すBOX offer
closed_boxes = {('hadou', 'sealed'), ('hadou', 'opened'), ('stormemerald', 'opened')}

# PSA10（カード名＋型番で一意に一致した25枚）  None = 買取締切
expo_psa = {
    ('ピカチュウ', '#173/165'): 10000,
    ('ヒトカゲ', '#168/165'): 9900,
    ('リザードン', '#187/184'): 8800,
    ('メガゲンガーex', '#230/193'): None,
    ('グレイシアVSTAR', '#217/172'): 10100,
    ('ルカリオVSTAR', '#226/172'): 7400,
    ('ニャースex', '#114/080'): 8900,
    ('メガフシギバナex', '#087/063'): None,
    ('カメックスex', '#202/165'): 24700,
    ('フシギバナex', '#200/165'): 21500,
    ('ミュウex', '#208/165'): 17800,
    ('リザードンVSTAR', '#212/172'): 20500,
    ('ミュウツーVSTAR', '#221/172'): 21000,
    ('ミミッキュV', '#233/184'): 19300,
    ('ブラッキーVMAX', '#245/184'): 21500,
    ('ピカチュウex', '#236/187'): 17800,
    ('リーリエのピッピex', '#126/100'): 27000,
    ('ピカチュウex', '#234/193'): 33000,
    ('ピカチュウex', '#136/106'): 33000,
    ('ピカチュウVMAX', '#279/184'): 33900,
    ('ゲッコウガex', '#090/066'): 38000,
    ('ギラティナVSTAR', '#261/172'): 34000,
    ('シロナのガブリアスex', '#087/063'): 43700,
    ('ピカチュウVMAX', '#223/184'): 35700,
    ('ヒビキのホウオウex', '#086/063'): 31500,
}


def ranks(doc, item_id, cond):
    item = next(b for b in doc['boxes'] if b['id'] == item_id)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price']))
    return out


def psa_ranks(doc, name, code):
    card = next(c for c in doc['psaCards'] if c['name'] == name and c.get('code') == code)
    offs = [o for o in card['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price']))
    return out


store_names = {s['id']: s['short'] for s in d['stores']}
changes = []
closed = []

# ---- BOX ----
for b in d['boxes']:
    keep = []
    for o in b['offers']:
        if o.get('storeId') != 'expo':
            keep.append(o)
            continue
        cond = o.get('cond') or 'sealed'
        key = (b['id'], cond)
        if key in closed_boxes:
            closed.append(('box', b['name'], cond, o['price']))
            continue
        new = expo[key]
        if o['price'] != new:
            changes.append(('box', b['name'], cond, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_EX
        o['note'] = NOTE_EX
        keep.append(o)
    b['offers'] = keep

# ---- PSA10 ----
for c in d['psaCards']:
    keep = []
    for o in c['offers']:
        if o.get('storeId') != 'expo':
            keep.append(o)
            continue
        k = (c['name'], c.get('code'))
        if k not in expo_psa:
            keep.append(o)
            continue
        new = expo_psa[k]
        if new is None:
            closed.append(('psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', o['price']))
            continue
        if o['price'] != new:
            changes.append(('psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_EX
        o['note'] = NOTE_EX_PSA
        keep.append(o)
    c['offers'] = keep

# 未マップ検出
mapped = {(c['name'], c.get('code')) for c in d['psaCards']}
missing = set(expo_psa) - mapped
if missing:
    raise SystemExit(f'unmapped expo psa: {sorted(missing)}')

print('=== changes ===')
for ch in changes:
    print(ch)
print('total changes', len(changes))
print('\n=== closed (removed) ===')
for c in closed:
    print(c)
print('total closed', len(closed))

print('\n=== rank moves (BOX) ===')
for kind, name, cond, old, new in changes:
    if kind != 'box':
        continue
    bid = next(b['id'] for b in d['boxes'] if b['name'] == name)
    ob = ranks(before, bid, cond).get('expo')
    nb = ranks(d, bid, cond).get('expo')
    item = next(b for b in d['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    top = [(o['price'], store_names[o['storeId']]) for o in offs[:3]]
    print(f'{name} {cond}: {old}->{new} rank {ob[0] if ob else "?"}->{nb[0] if nb else "?"} top3 {top}')

print('\n=== closed impact ===')
for kind, name, cond, old in closed:
    if kind != 'box':
        continue
    bid = next(b['id'] for b in d['boxes'] if b['name'] == name)
    ob = ranks(before, bid, cond).get('expo')
    item = next(b for b in d['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    print(f'{name} {cond}: old {old} rank {ob[0]} removed -> top3 {[(o["price"], store_names[o["storeId"]]) for o in offs[:3]]}')

print('\n=== PSA10 rank moves ===')
for kind, name, cond, old, new in changes:
    if kind != 'psa':
        continue
    nm, code = name.rsplit(' ', 1)
    ob = psa_ranks(before, nm, code).get('expo')
    nb = psa_ranks(d, nm, code).get('expo')
    print(f'{name}: {old}->{new} rank {ob[0] if ob else "?"}->{nb[0] if nb else "?"}')
print('\n=== PSA10 closed ===')
for kind, name, cond, old in closed:
    if kind != 'psa':
        continue
    nm, code = name.rsplit(' ', 1)
    ob = psa_ranks(before, nm, code).get('expo')
    print(f'{name}: old {old} rank {ob[0] if ob else "?"} removed')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nwrote prices only (notices/note/updatedAt pending)')
