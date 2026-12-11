# -*- coding: utf-8 -*-
"""2026-12-11 11:49枠: Web組10分監視の検知（買取EXPO）を実ページで取り直して反映。

取得（2026-12-11 11:49 JST・ブラウザでレンダリング後の実DOM＝買取価格一覧のカード表示）:
  買取EXPO https://kaitori-expo.com/expo-build/cms/buyback/
  最終更新 2026-12-11 11:49 JST・全1,045商品（ポケカ287・ワンピ90・PSA 543）
  「最終確認：12/11 11:50」はページの時計なので、更新時刻は 11:49 固定表示の方を使用。
  掲載30BOX（シュリンク有無）・ワンピBOX12種・PSA10の型番一致25枚を1件ずつ照合。
  商品ごとの買取可否は価格の代わりに「買取締切」表示で判別。

結果: 下の print 参照。買取締切が解除されたBOX 3件（ハドウシーカー有無・
      ストームエメラルダ無）とPSA10 2枚（メガゲンガーex 230/193・メガフシギバナex 087/063）は
      比較に戻す。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-11'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_EX = 'https://kaitori-expo.com/expo-build/cms/buyback/'
NOTE_EX = '買取EXPO公式 買取価格一覧（2026-12-11 11:49 JST更新・大須店13:00-19:00）'
NOTE_EX_PSA = '買取EXPO公式 買取価格一覧 PSA10（2026-12-11 11:49 JST更新・型番一致）'

# 実DOMのカード表示そのまま（()内はDOMのラベル）
expo = {
    ('hadou', 'sealed'): 6600, ('hadou', 'opened'): 6200,
    ('30th', 'sealed'): 18500, ('30th', 'opened'): 16700,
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
    ('op18', 'sealed'): 7000,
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

# PSA10（カード名＋型番で一意に一致した25枚）None = 買取締切
expo_psa = {
    ('ピカチュウ', '#173/165'): 10400,
    ('ヒトカゲ', '#168/165'): 10300,
    ('リザードン', '#187/184'): 8800,
    ('メガゲンガーex', '#230/193'): 5300,
    ('グレイシアVSTAR', '#217/172'): 10100,
    ('ルカリオVSTAR', '#226/172'): 7800,
    ('ニャースex', '#114/080'): 9100,
    ('メガフシギバナex', '#087/063'): 8500,
    ('カメックスex', '#202/165'): 24600,
    ('フシギバナex', '#200/165'): 21500,
    ('ミュウex', '#208/165'): 17900,
    ('リザードンVSTAR', '#212/172'): 20700,
    ('ミュウツーVSTAR', '#221/172'): 21400,
    ('ミミッキュV', '#233/184'): 20000,
    ('ブラッキーVMAX', '#245/184'): 21500,
    ('ピカチュウex', '#236/187'): 17800,
    ('リーリエのピッピex', '#126/100'): 27100,
    ('ピカチュウex', '#234/193'): 32800,
    ('ピカチュウex', '#136/106'): 33100,
    ('ピカチュウVMAX', '#279/184'): 33900,
    ('ゲッコウガex', '#090/066'): 38200,
    ('ギラティナVSTAR', '#261/172'): 35000,
    ('シロナのガブリアスex', '#087/063'): 43700,
    ('ピカチュウVMAX', '#223/184'): 35100,
    ('ヒビキのホウオウex', '#086/063'): 31500,
}

DRY = False


def ranks(doc, item_id, cond):
    item = next(b for b in doc['boxes'] if b['id'] == item_id)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price'], len(offs)))
    return out


def psa_ranks(doc, name, code):
    card = next(c for c in doc['psaCards'] if c['name'] == name and c.get('code') == code)
    offs = [o for o in card['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price'], len(offs)))
    return out


store_names = {s['id']: s['short'] for s in d['stores']}
changes = []
added = []

# ---------- BOX ----------
for b in d['boxes']:
    ids = {o.get('storeId') for o in b['offers']}
    # 掲載している全cond（有/無）を対象に、expo offerを作り直す
    for (bid, cond), new in expo.items():
        if bid != b['id']:
            continue
        cur = next((o for o in b['offers'] if o.get('storeId') == 'expo' and (o.get('cond') or 'sealed') == cond), None)
        if cur is None:
            added.append(('box', b['name'], cond, None, new))
            b['offers'].insert(0, {
                'storeId': 'expo', 'type': 'buy', 'cond': cond, 'price': new,
                'asOf': TODAY, 'source': 'actual', 'sourceUrl': U_EX, 'note': NOTE_EX,
            })
        else:
            if cur['price'] != new:
                changes.append(('box', b['name'], cond, cur['price'], new))
            cur['price'] = new
            cur['asOf'] = TODAY
            cur['source'] = 'actual'
            cur['sourceUrl'] = U_EX
            cur['note'] = NOTE_EX

# 未マップ検出（データ側にexpo offerがあるのに今回値がないBOX）
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') == 'expo' and (b['id'], o.get('cond') or 'sealed') not in expo:
            raise SystemExit(f'unmapped box offer still present: {b["id"]} {o.get("cond")}')

# ---------- PSA10 ----------
for c in d['psaCards']:
    k = (c['name'], c.get('code'))
    if k not in expo_psa:
        continue
    new = expo_psa[k]
    cur = next((o for o in c['offers'] if o.get('storeId') == 'expo'), None)
    if new is None:
        if cur is not None:
            c['offers'] = [o for o in c['offers'] if o.get('storeId') != 'expo']
            changes.append(('psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', cur['price'], '締切'))
        continue
    if cur is None:
        added.append(('psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', None, new))
        c['offers'].insert(0, {
            'storeId': 'expo', 'type': 'buy', 'cond': 'psa10', 'price': new,
            'asOf': TODAY, 'source': 'actual', 'sourceUrl': U_EX, 'note': NOTE_EX_PSA,
        })
    else:
        if cur['price'] != new:
            changes.append(('psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', cur['price'], new))
        cur['price'] = new
        cur['asOf'] = TODAY
        cur['source'] = 'actual'
        cur['sourceUrl'] = U_EX
        cur['note'] = NOTE_EX_PSA

# データ側のexpo PSAで今回の照合対象にないもの（型番未記録の12/06分10枚）
untouched = [c['name'] for c in d['psaCards'] if any(o.get('storeId') == 'expo' for o in c['offers']) and (c['name'], c.get('code')) not in expo_psa]
print('untouched expo PSA (型番未記録・据え置き):', len(untouched), untouched)

print('\n=== price changes ===')
for ch in changes:
    print(ch)
print('total changes', len(changes))
print('\n=== added back ===')
for a in added:
    print(a)
print('total added', len(added))

print('\n=== BOX rank moves ===')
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
    print(f'{name} {cond}: {old}->{new} rank {ob[0] if ob else "?"}/{ob[2] if ob else "?"} -> {nb[0]}/{nb[2]} top3 {top}')

print('\n=== PSA10 rank moves ===')
for kind, name, cond, old, new in changes:
    if kind != 'psa':
        continue
    nm, code = name.rsplit(' ', 1)
    ob = psa_ranks(before, nm, code).get('expo')
    nb = psa_ranks(d, nm, code).get('expo')
    print(f'{name}: {old}->{new} rank {ob[0] if ob else "-"}/{ob[2] if ob else "-"} -> {nb[0]}/{nb[2]}')

if DRY:
    print('\n[DRY RUN] data.json not written')
    raise SystemExit(0)

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nwrote prices only (notices/note/updatedAt pending)')
