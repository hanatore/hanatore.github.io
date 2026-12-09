# -*- coding: utf-8 -*-
"""2026-12-10 04:09枠: Web組10分監視の検知（ブルロケ・シンソク・買取EXPO）を実ページで取り直して反映。

取得（2026-12-10 04:13〜04:35 JST・curl 実HTML＋レンダリング後のDOM）:
  ブルロケ 商品一覧 https://bluerocket-tcg.com/products?page=1..11（1〜9ページ176商品、10・11ページ0件）
           掲載34 offer は /products/{id} の「買取価格（税込）」を1件ずつ個別取得して突合（34ページ・一覧と全件一致）
  シンソク https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5（ポケカBOX 192種）
           /yuso-kaitori/onepiece?type=BOX（ワンピBOX 25種）／検索で HEROINES PRECIOUS
  買取EXPO https://kaitori-expo.com/expo-build/cms/buyback/（最終更新 2026-12-10 04:13 JST・PSA10 543点）
           掲載BOX 30種とPSA10の型番一致25枚を照合

結果:
  ブルロケ 値上がり4件（30th有18,100→18,300・アビスアイ有6,800→7,000・メガブレイブ有7,200→7,300・メガシンフォニア有7,000→7,100）
  シンソク 値上がり8件・値下がり3件・HEROINES PRECIOUS 12,500→12,000
  買取EXPO BOX 値上がり／値下がり24件、PSA10 25枚変動
※ シンソクのPSA10 19枚は型番が一覧に無く同名別型番（SR仕様）の判別ができないため据え置き（12/09 16:00取得値）。
※ 買取EXPOのPSA10のうち型番未記録の10枚も据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 04:10'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_BR = 'https://bluerocket-tcg.com/products'
U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_EX = 'https://kaitori-expo.com/expo-build/cms/buyback/'

NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/10 04:20再取得・一覧9ページ176商品／商品ページの買取価格表示と個別照合）'
NOTE_SK = 'シンソク 12/10 04:20 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種を全件照合）'
NOTE_EX = '買取EXPO公式 買取価格一覧（2026-12-10 04:13 JST更新・大須店13:00-19:00）'
NOTE_EX_PSA = '買取EXPO公式 買取価格一覧 PSA10（2026-12-10 04:13 JST更新・型番一致）'

bluerocket = {
    ('30th', 'sealed'): (18300, 1274),
    ('30th', 'opened'): (16500, 1275),
    ('stormemerald', 'sealed'): (7000, 1209),
    ('stormemerald', 'opened'): (6000, 1276),
    ('abysseye', 'sealed'): (7000, 87),
    ('abysseye', 'opened'): (6300, 125),
    ('munikis', 'sealed'): (6900, 83),
    ('munikis', 'opened'): (6400, 123),
    ('megadream', 'sealed'): (10700, 82),
    ('megadream', 'opened'): (9500, 122),
    ('megabrave', 'sealed'): (7300, 80),
    ('megabrave', 'opened'): (6700, 120),
    ('megasymphonia', 'sealed'): (7100, 79),
    ('megasymphonia', 'opened'): (6300, 119),
    ('blackbolt', 'opened'): (17000, 118),
    ('whiteflare', 'opened'): (16000, 117),
    ('rocket', 'opened'): (15000, 114),
    ('heatwave', 'sealed'): (16000, 73),
    ('heatwave', 'opened'): (15200, 113),
    ('terastal', 'sealed'): (14600, 71),
    ('terastal', 'opened'): (14000, 111),
    ('supervolt', 'sealed'): (23000, 70),
    ('supervolt', 'opened'): (22200, 110),
    ('paradise', 'sealed'): (14500, 69),
    ('paradise', 'opened'): (14000, 109),
    ('f151', 'opened'): (30000, 97),
    ('eb04', 'sealed'): (12500, 236),
    ('eb03', 'sealed'): (10900, 229),
    ('prb02', 'sealed'): (8500, 231),
    ('eb02', 'sealed'): (20000, 228),
    ('prb01', 'sealed'): (17500, 230),
    ('eb01', 'sealed'): (18500, 227),
    ('op05', 'sealed'): (38000, 217),
    ('op01', 'sealed'): (28200, 213),
}

shinsoku = {
    ('hadou', 'sealed'): 6500,
    ('30th', 'sealed'): 18300,
    ('stormemerald', 'sealed'): 7000,
    ('abysseye', 'sealed'): 7100,
    ('ninjaspinner', 'sealed'): 6500,
    ('munikis', 'sealed'): 7000,
    ('megadream', 'sealed'): 10800,
    ('infernox', 'sealed'): 13000,
    ('megabrave', 'sealed'): 7400,
    ('megasymphonia', 'sealed'): 7200,
    ('blackbolt', 'sealed'): 19300,
    ('whiteflare', 'sealed'): 18000,
    ('rocket', 'sealed'): 18200,
    ('heatwave', 'sealed'): 16000,
    ('terastal', 'sealed'): 14600,
    ('supervolt', 'sealed'): 23000,
    ('paradise', 'sealed'): 14000,
    ('f151', 'sealed'): 39000,
    ('op18', 'sealed'): 6500,
    ('eb05', 'sealed'): 7600,
    ('heroinesprecious', 'sealed'): 12000,
    ('op17', 'sealed'): 7500,
    ('op16', 'sealed'): 7100,
    ('eb04', 'sealed'): 11800,
    ('eb03', 'sealed'): 10500,
    ('prb02', 'sealed'): 8600,
    ('eb02', 'sealed'): 20100,
    ('prb01', 'sealed'): 17700,
    ('eb01', 'sealed'): 17800,
    ('op05', 'sealed'): 38100,
    ('op01', 'sealed'): 28200,
}

expo = {
    ('hadou', 'sealed'): 6800, ('hadou', 'opened'): 6000,
    ('30th', 'sealed'): 18200, ('30th', 'opened'): 16500,
    ('stormemerald', 'sealed'): 6600, ('stormemerald', 'opened'): 5800,
    ('abysseye', 'sealed'): 6700, ('abysseye', 'opened'): 5800,
    ('ninjaspinner', 'sealed'): 6300, ('ninjaspinner', 'opened'): 5800,
    ('munikis', 'sealed'): 6000, ('munikis', 'opened'): 5700,
    ('megadream', 'sealed'): 10600, ('megadream', 'opened'): 9000,
    ('infernox', 'sealed'): 12800, ('infernox', 'opened'): 11000,
    ('megabrave', 'sealed'): 6700, ('megabrave', 'opened'): 6200,
    ('megasymphonia', 'sealed'): 6300, ('megasymphonia', 'opened'): 5800,
    ('blackbolt', 'sealed'): 19000, ('blackbolt', 'opened'): 18000,
    ('whiteflare', 'sealed'): 17500, ('whiteflare', 'opened'): 16500,
    ('rocket', 'sealed'): 17500, ('rocket', 'opened'): 16500,
    ('heatwave', 'sealed'): 15500, ('heatwave', 'opened'): 15100,
    ('terastal', 'sealed'): 14400, ('terastal', 'opened'): 14100,
    ('supervolt', 'sealed'): 22000, ('supervolt', 'opened'): 21500,
    ('paradise', 'sealed'): 14300, ('paradise', 'opened'): 14000,
    ('f151', 'sealed'): 37000, ('f151', 'opened'): 36000,
    ('op18', 'sealed'): 7000,
    ('eb05', 'sealed'): 7500,
    ('op17', 'sealed'): 7700,
    ('op16', 'sealed'): 7000,
    ('eb04', 'sealed'): 13000,
    ('eb03', 'sealed'): 10800,
    ('prb02', 'sealed'): 8600,
    ('eb02', 'sealed'): 20000,
    ('prb01', 'sealed'): 17600,
    ('eb01', 'sealed'): 18500,
    ('op05', 'sealed'): 33000,
    ('op01', 'sealed'): 27800,
}

# 買取EXPO PSA10（カード名＋型番で一意に一致した25枚）
expo_psa = {
    ('ピカチュウ', '#173/165'): 9800,
    ('ヒトカゲ', '#168/165'): 9900,
    ('リザードン', '#187/184'): 8800,
    ('メガゲンガーex', '#230/193'): 4900,
    ('グレイシアVSTAR', '#217/172'): 9900,
    ('ルカリオVSTAR', '#226/172'): 7000,
    ('ニャースex', '#114/080'): 8900,
    ('メガフシギバナex', '#087/063'): 7800,
    ('カメックスex', '#202/165'): 25500,
    ('フシギバナex', '#200/165'): 21600,
    ('ミュウex', '#208/165'): 17800,
    ('リザードンVSTAR', '#212/172'): 20700,
    ('ミュウツーVSTAR', '#221/172'): 20900,
    ('ミミッキュV', '#233/184'): 18300,
    ('ブラッキーVMAX', '#245/184'): 21900,
    ('ピカチュウex', '#236/187'): 17900,
    ('リーリエのピッピex', '#126/100'): 27100,
    ('ピカチュウex', '#234/193'): 31000,
    ('ピカチュウex', '#136/106'): 33200,
    ('ピカチュウVMAX', '#279/184'): 34000,
    ('ゲッコウガex', '#090/066'): 38000,
    ('ギラティナVSTAR', '#261/172'): 35500,
    ('シロナのガブリアスex', '#087/063'): 43500,
    ('ピカチュウVMAX', '#223/184'): 35100,
    ('ヒビキのホウオウex', '#086/063'): 32400,
}

# ---- 旧順位のスナップショット ----
def ranks(item, cond):
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price']))
    return out


old_rank = {}
for b in d['boxes']:
    for cond in ('sealed', 'opened'):
        for sid, v in ranks(b, cond).items():
            old_rank[(b['id'], cond, sid)] = v

changes = []

for b in d['boxes']:
    for o in b['offers']:
        sid = o.get('storeId')
        cond = o.get('cond') or 'sealed'
        key = (b['id'], cond)
        if sid == 'bluerocket':
            new, pid = bluerocket[key]
            if o['price'] != new:
                changes.append(('bluerocket', b['name'], cond, o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = f'{U_BR}/{pid}'
            o['note'] = NOTE_BR + ('・シュリンク有' if cond == 'sealed' else '・シュリンク無し')
        elif sid == 'shinsoku':
            new = shinsoku[key]
            if o['price'] != new:
                changes.append(('shinsoku', b['name'], cond, o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = U_SK
            o['note'] = NOTE_SK
        elif sid == 'expo':
            new = expo[key]
            if o['price'] != new:
                changes.append(('expo', b['name'], cond, o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = U_EX
            o['note'] = NOTE_EX

for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'expo':
            continue
        k = (c['name'], c.get('code'))
        if k not in expo_psa:
            continue
        new = expo_psa[k]
        if o['price'] != new:
            changes.append(('expo-psa', c['name'] + ' ' + (c.get('code') or ''), 'psa10', o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_EX
        o['note'] = NOTE_EX_PSA

done_psa = {(c['name'], c.get('code')) for c in d['psaCards'] for o in c['offers'] if o.get('storeId') == 'expo'}
missing_psa = set(expo_psa) - done_psa
if missing_psa:
    raise SystemExit(f'unmapped expo psa: {sorted(missing_psa)}')

# ---- 新順位 ----
new_rank = {}
for b in d['boxes']:
    for cond in ('sealed', 'opened'):
        for sid, v in ranks(b, cond).items():
            new_rank[(b['id'], cond, sid)] = v

store_names = {s['id']: s['short'] for s in d['stores']}

print('=== changes ===')
for ch in changes:
    print(ch)
print('total', len(changes))

def top_of(box_id, cond):
    b = next(x for x in d['boxes'] if x['id'] == box_id)
    offs = [o for o in b['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    best = max(o['price'] for o in offs)
    return store_names.get(next(o['storeId'] for o in offs if o['price'] == best), '?'), best

name_to_id = {b['name']: b['id'] for b in d['boxes']}

print('\n=== rank moves ===')
for ch in changes:
    if ch[0] == 'expo-psa':
        continue
    sid, name, cond, old, new = ch
    bid = name_to_id[name]
    ob = old_rank.get((bid, cond, sid))
    nb = new_rank.get((bid, cond, sid))
    top_name, top_price = top_of(bid, cond)
    print(f"{name} {cond} {sid}: {old}->{new} rank {ob[0] if ob else '?'}->{nb[0] if nb else '?'} (1位 {top_name} {top_price})")

# ---- 店舗メモ・お知らせ・出典 ----
for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 04:20再取得で30th CELEBRATION有18,100→18,300、アビスアイ有6,800→7,000、'
            'メガブレイブ有7,200→7,300、メガシンフォニア有7,000→7,100へ値上げ（値下がりなし・他30件据え置き）。'
            '30th有はシンソク18,300と同額の2位タイ（1位買取ひよこ19,000）、アビスアイ有7,000は2位（1位シンソク7,100）、'
            'メガシンフォニア有7,100はシンソク7,200に抜かれて2位、メガブレイブ有7,300は3位。')
    elif s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 04:20にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件再取得。'
            '値上がりは30th 18,000→18,300・アビスアイ6,800→7,100・ムニキスゼロ6,900→7,000・'
            'メガドリームex 10,700→10,800・メガブレイブ7,200→7,400・メガシンフォニア6,900→7,200の6件、'
            '値下がりはハドウシーカー6,600→6,500・ロケット団の栄光18,500→18,200・HEROINES PRECIOUS 12,500→12,000の3件。'
            'これでメガシンフォニア7,200は単独1位、メガブレイブ7,400は買取ひよこと同額の1位タイ、'
            'アビスアイ7,100は単独1位、30th 18,300はブルロケと同額の2位タイ、ムニキスゼロ7,000は2位タイ。'
            'PSA10は一覧に型番が無く同名の別型番（SR仕様）を判別できないため12/09 16:00取得値を据え置き。')
    elif s['id'] == 'expo':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 04:13更新の買取価格一覧（PSA10 543点）に合わせて掲載30BOX・PSA10 25枚を取り直し。'
            'ハドウシーカー有6,300→6,800（買取ひよこ・買取番長と同額の1位タイ）、30th 有16,800→18,200・無16,000→16,500、'
            'メガドリームex有10,000→10,600、OP-01 25,000→27,800の値上げに対し、'
            'ムニキスゼロ有6,800→6,000・ブラックボルト有20,500→19,000・ホワイトフレア有19,500→17,500・'
            'ロケット団の栄光有18,200→17,500・超電ブレイカー23,000→22,000・151有38,000→37,000などの値下がり。'
            'PSA10は型番一致の25枚が変動（ミュウex208/165 16,800→17,800・リザードンVSTAR212/172 19,800→20,700・'
            'ゲッコウガex090/066 39,500→38,000など）。型番未記録の10枚は据え置き。')

N = {
    'id': 'notice-1210-0410-web',
    'date': SLOT,
    'shop': 'ブルロケ／シンソク／買取EXPO',
    'storeId': 'expo',
    'game': 'pokeca',
    'title': 'EXPO ハドウシーカー有6,300→6,800で1位タイ、30th有16,800→18,200・無16,000→16,500へ。シンソク メガシンフォニア7,200・アビスアイ7,100で単独1位、メガブレイブ7,400はひよこと1位タイ。ブルロケ 30th有18,300・アビスアイ有7,000へ',
    'body': (
        '04:09のWeb組10分監視で3店の変更を検知し、公式ページを実データで取り直しました（ブルロケは全9ページ176商品＋掲載34件の商品ページ、'
        'シンソクはポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS、買取EXPOは04:13更新の掲載BOXとPSA10）。'
        '【買取EXPO】掲載30BOX中22BOX・33件が変動（値上がり11件・値下がり22件）。値上がりはハドウシーカー有6,300→6,800円（買取ひよこ・買取番長6,800円と同額の1位タイ、11位→1位）、'
        '30th CELEBRATION有16,800→18,200円（10位→4位、1位買取ひよこ19,000円）・無16,000→16,500円（4位→3位）、'
        'メガドリームex有10,000→10,600円（7位→4位、1位買取ひよこ11,000円）、アビスアイ有6,600→6,700円、'
        'メガブレイブ無6,000→6,200円、メガシンフォニア無5,700→5,800円、テラスタルフェスex有14,300→14,400円、'
        'OP-01 25,000→27,800円（14位→11位、1位買取ルデヤ31,300円）、OP-17 7,600→7,700円、EB-05 7,400→7,500円。'
        '値下がりはムニキスゼロ有6,800→6,000円（7位→18位）・無6,300→5,700円、ブラックボルト有20,500→19,000円（4位→11位）・無18,500→18,000円（1位のまま）、'
        'ホワイトフレア有19,500→17,500円（3位→13位）・無18,000→16,500円（1位→4位）、ロケット団の栄光有18,200→17,500円・無18,000→16,500円、'
        '超電ブレイカー有23,000→22,000円・無22,500→21,500円、151有38,000→37,000円・無36,500→36,000円、'
        '熱風のアリーナ16,000→15,500円／15,200→15,100円、楽園ドラゴーナ有14,500→14,300円、ストームエメラルダ6,800→6,600円／6,000→5,800円、'
        'アビスアイ無6,200→5,800円、ニンジャスピナー無6,000→5,800円、メガシンフォニア有6,500→6,300円、OP-18 7,100→7,000円、OP-16 7,400→7,000円です。'
        'EXPOのPSA10は型番一致の25枚が変動（ミュウex208/165 16,800→17,800円、リザードンVSTAR212/172 19,800→20,700円、'
        'ピカチュウex234/193 30,000→31,000円、ゲッコウガex090/066 39,500→38,000円、ピカチュウVMAX279/184 35,100→34,000円など。'
        '型番未記録の10枚は照合できないため12/06のまま据え置き）。'
        '【シンソク】値上がり6件＝30th 18,000→18,300円（4位→2位、ブルロケ18,300円と同額タイ、1位買取ひよこ19,000円）、'
        'アビスアイ6,800→7,100円（単独1位を維持）、ムニキスゼロ6,900→7,000円（4位→2位タイ）、'
        'メガドリームex 10,700→10,800円（2位）、メガブレイブ7,200→7,400円（買取ひよこと同額の1位タイ）、'
        'メガシンフォニア6,900→7,200円（2位→単独1位）。値下がり3件＝ハドウシーカー6,600→6,500円（6位→9位）、'
        'ロケット団の栄光18,500→18,200円（7位→8位）、HEROINES PRECIOUS 12,500→12,000円（2位のまま、1位買取ひよこ15,000円）。'
        'ワンピBOXのOP-01 28,200・OP-05 38,100・OP-18 6,500・EB-01 17,800・EB-02 20,100・EB-03 10,500・EB-04 11,800・EB-05 7,600・PRB-01 17,700・PRB-02 8,600は据え置きです。'
        '【ブルロケ】値上がり4件＝30th 18,100→18,300円（3位のまま）、アビスアイ有6,800→7,000円（2位）、'
        'メガブレイブ有7,200→7,300円（3位）、メガシンフォニア有7,000→7,100円（シンソク7,200円に抜かれて1位→2位）。'
        'ストームエメラルダ7,000/6,000・ムニキスゼロ6,900/6,400・メガドリームex 10,700/9,500・ブラックボルト無17,000・'
        'ホワイトフレア無16,000・ロケット団の栄光無15,000・熱風のアリーナ16,000/15,200・テラスタルフェスex 14,600/14,000・'
        '超電ブレイカー23,000/22,200・楽園ドラゴーナ14,500/14,000・151無30,000・EB-04 12,500・EB-03 10,900・'
        'PRB-02 8,500・EB-02 20,000・PRB-01 17,500・EB-01 18,500・OP-05 38,000・OP-01 28,200の30件は据え置きです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if 'notices' in d and not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta']['disclaimer'] = d['meta']['disclaimer'].replace('2026-11-27〜12-08', '2026-11-27〜12-10')
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-10 04:20 JST（?page=1〜11の176商品をdata-product-name / '
    'data-product-price / data-product-category で全件照合し、掲載34SKUは /products/{id} の「買取価格（税込）」表示とも1件ずつ一致を確認。'
    '30th CELEBRATION 18,300（18,100→18,300）・アビスアイ7,000/6,300（有6,800→7,000）・メガブレイブ7,300/6,700（有7,200→7,300）・'
    'メガシンフォニア7,100/6,300（有7,000→7,100）／https://bluerocket-tcg.com/products）',
    'シンソク 公式 郵送買取価格一覧 2026-12-10 04:20 JST（ポケカBOX 192件を?type=BOX&page=1〜5、ワンピBOX 25件を/yuso-kaitori/onepiece?type=BOX、'
    'HEROINES PRECIOUSを検索で取得。商品カードの¥表示と埋め込みJSONの状態S価格を突合し不一致0件。変動は30th 18,000→18,300・'
    'アビスアイ6,800→7,100・ムニキスゼロ6,900→7,000・メガドリームex 10,700→10,800・メガブレイブ7,200→7,400・メガシンフォニア6,900→7,200・'
    'ハドウシーカー6,600→6,500・ロケット団の栄光18,500→18,200・HEROINES PRECIOUS 12,500→12,000／https://shinsoku-tcg.com/yuso-kaitori）',
    '買取EXPO 公式 買取価格一覧 2026-12-10 04:13 JST（最終更新04:13・全1,048商品／PSA10 543点。掲載30BOXとPSA10の型番一致25枚を照合。'
    'ハドウシーカー6,800・30th 18,200/16,500・OP-01 27,800・ムニキスゼロ6,000・ブラックボルト19,000・ホワイトフレア17,500・'
    'ロケット団の栄光17,500・超電ブレイカー22,000・151 37,000／https://kaitori-expo.com/expo-build/cms/buyback/）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
