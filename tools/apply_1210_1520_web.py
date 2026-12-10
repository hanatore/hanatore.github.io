# -*- coding: utf-8 -*-
"""2026-12-10 15:20枠: Web組10分監視（15:19検知）のブルロケ・海峡通信・シンソクを実ページで取り直して反映。

取得（2026-12-10 15:20〜15:25 JST・実HTML）:
  Blue Rocket 商品一覧 https://bluerocket-tcg.com/products?page=1..10（9ページ176商品・
    data-product-id/name/price/category を全件照合、掲載34SKUと突合）
  変動2件は /products/{id} の「買取価格（税込）」表示を個別に取得して一致を確認
  海峡通信 https://www.mobile-ichiban.com/Prod/3/04 全2ページ30商品（page1はcurl、
    page2はブラウザでページャー2）→ 掲載5BOX・店舗note記載価格は据え置き
  シンソク /api/items（ポケカBOX192・ワンピBOX25・HEROINES・PSA10 790件）→ 差分ゼロ

結果（ブルロケ）:
  メガブレイブ シュリンク有 7,400 -> 7,500（2位タイ -> シンソクと1位タイ）
  メガシンフォニア シュリンク無 6,400 -> 6,200（単独1位のまま、2位EXPO大須5,800）
  他の32SKUは据え置き。ブラックボルトDX/ホワイトフレアDXは別商品なので混同しない。

海峡通信の15:19検知はページ1の価格1件（監視シグネチャのハッシュ照合で
Pokemon GO Plus+ 9,500 -> 8,000 と特定・トレカ対象外）。掲載5BOXは据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 15:20'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
U_BR = 'https://bluerocket-tcg.com/products'
U_KK = 'https://www.mobile-ichiban.com/Prod/3/04'
U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_BR = 'ブルロケ秋葉原 公式商品ページ（12/10 15:21再取得・一覧9ページ176商品を全件照合／変動分は商品ページの買取価格表示と個別照合）'
NOTE_KK = 'モバイル一番（海峡通信）公式サイト ポケモン トレーディングカード買取表（更新日:2026年12月10日・新品/シュリンク付き未開封・12/10 15:22に全30商品2ページ再確認）'

# 掲載34SKUのうち実ページで変動していた2件（他32件は据え置き）
new_prices = {
    ('megabrave', 'sealed'): 7500,
    ('megasymphonia', 'opened'): 6200,
}
# 海峡通信 掲載5BOX（据え置き確認済み）
KAikyo_prices = {
    'hadou': 6600,
    '30th': 15000,
    'stormemerald': 6000,
    'megadream': 9500,
    'f151': 40500,
}

store_names = {s['id']: s['short'] for s in d['stores']}


def ranks(box, cond, override=None):
    offs = [o for o in box['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    lst = [(o['storeId'], override if override is not None and o['storeId'] == 'bluerocket' else o['price']) for o in offs]
    lst.sort(key=lambda x: -x[1])
    best = lst[0][1]
    r = [i for i, (s, p) in enumerate(lst) if s == 'bluerocket'][0] + 1
    return r, len(lst), best, [store_names.get(s, s) for s, p in lst if p == best]


old_rank = {}
for b in d['boxes']:
    for (bid, cond), _ in new_prices.items():
        if b['id'] == bid:
            old_rank[(bid, cond)] = ranks(b, cond)

changed = []
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'bluerocket':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key in new_prices and o['price'] != new_prices[key]:
            changed.append((b['id'], b['name'], key[1], o['price'], new_prices[key]))
            o['price'] = new_prices[key]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_BR
        o['note'] = NOTE_BR

print('=== bluerocket changes ===')
for bid, nm, cond, was, nowp in changed:
    r = old_rank[(bid, cond)]
    n = ranks(next(b for b in d['boxes'] if b['id'] == bid), cond)
    print(f'{nm} ({cond}): {was} -> {nowp} rank {r[0]}/{r[1]} -> {n[0]}/{n[1]} 1位 {n[2]} {" / ".join(n[3])}')
print('total', len(changed))

# 海峡通信 掲載5BOX: 実ページ確認値と一致するか（据え置き確認）
kk_bad = []
for b in d['boxes']:
    if b['id'] not in KAikyo_prices:
        continue
    for o in b['offers']:
        if o.get('storeId') != 'kaikyo':
            continue
        if o['price'] != KAikyo_prices[b['id']]:
            kk_bad.append((b['id'], o['price'], KAikyo_prices[b['id']]))
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_KK
        o['note'] = NOTE_KK
if kk_bad:
    raise SystemExit('kaikyo mismatch: ' + str(kk_bad))
print('kaikyo 5BOX unchanged')

N = {
    'id': 'notice-1210-1520-web',
    'date': SLOT,
    'shop': 'ブルロケ（秋葉原）',
    'storeId': 'bluerocket',
    'game': 'pokeca',
    'title': 'ブルロケ 12/10 15:20：メガブレイブ シュリンク有7,400→7,500でシンソクと1位タイ、メガシンフォニア無6,400→6,200（単独1位のまま）／海峡通信・シンソクは据え置き',
    'body': (
        '15:19のWeb組10分監視で検知したブルロケ・海峡通信・シンソクの変更を、15:21〜15:25に各公式ページの実データで取り直しました。'
        'ブルロケは公式商品一覧（全9ページ・176商品）でハナトレ掲載34SKUを全件照合し、変動は2件です。'
        'メガブレイブ シュリンク有が7,400→7,500円で、シンソク7,500円と同額の1位タイへ（直前は2位タイ、'
        '3位タイに買取ひよこ7,400円・サムライ6,800円）。'
        'メガシンフォニア シュリンク無が6,400→6,200円へ値下げしましたが、2位EXPO大須5,800円との差は400円で単独1位のままです。'
        '変動2件は各商品ページの「買取価格（税込）」表示でも同額を確認しました。'
        '30th シュリンク有18,500・無17,000、アビスアイ7,100/6,300、ムニキスゼロ7,000/6,400、メガドリームex有10,800・無9,800、'
        'メガシンフォニア有7,200、ロケット団の栄光無15,500、超電ブレイカー22,500/22,200、151無30,000ほか32SKUは据え置きです。'
        '海峡通信は全2ページ30商品を確認し、掲載5BOXは据え置き（ハドウシーカー6,600・30th CELEBRATION 15,000・'
        'ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500）。'
        '店舗note記載のエーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000・イーブイヒーローズ110,000・蒼空ストリーム180,000・'
        'タッグオールスターズ181,000・25th GOLDEN BOX 155,000も実ページと一致しています。'
        '15:19検知のページ1の価格差は、監視シグネチャのハッシュ照合でPokemon GO Plus+ 9,500→8,000と特定でき、トレカ対象外でした。'
        'シンソクは公式APIでポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得し、全件据え置き（差分ゼロ）です。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}
for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'Blue Rocket（ブルロケ）秋葉原昭和通り店 公式商品ページ 2026-12-10 15:21 JST'
    '（?page=1〜9の176商品をdata-product-id/name/price/categoryで全件照合し、掲載34SKUの変動2件は'
    '/products/{id}の「買取価格（税込）」表示とも一致を確認。メガブレイブ シュリンク有7,400→7,500（シンソクと1位タイ）、'
    'メガシンフォニア シュリンク無6,400→6,200（単独1位のまま）、他32件は据え置き／'
    'https://bluerocket-tcg.com/products）',
    '海峡通信（モバイル一番）名古屋大須店 公式サイト 2026-12-10 15:22 JST'
    '（ポケモン トレーディングカード買取表 全2ページ30商品を実HTMLで確認。掲載5BOX＝ハドウシーカー6,600・'
    '30th CELEBRATION 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500は据え置き、'
    '店舗note記載のエーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000・25th GOLDEN BOX 155,000等も一致。'
    '15:19検知のページ1価格差はPokemon GO Plus+ 9,500→8,000（トレカ対象外）／'
    'https://www.mobile-ichiban.com/Prod/3/04）',
    'シンソク 公式 郵送買取価格一覧 2026-12-10 15:25 JST'
    '（/api/items でポケカBOX192件・ワンピBOX25件・HEROINES PRECIOUS・PSA10 790件から型番＋PSA10タグ一致19枚を再取得。'
    '掲載31BOX＋PSA10 19枚はすべて据え置き＝15:19検知分の差分ゼロ／https://shinsoku-tcg.com/yuso-kaitori）',
]

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 15:20再取得（一覧9ページ176商品・掲載34SKU）でメガブレイブ シュリンク有7,400→7,500（シンソクと1位タイ）、'
            'メガシンフォニア シュリンク無6,400→6,200（単独1位のまま／2位EXPO大須5,800）。他32SKUは据え置き。')
    if s['id'] == 'kaikyo':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 15:22にも全30商品・2ページを再確認し、掲載5BOX（ハドウシーカー6,600・30th 15,000・'
            'ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500）とnote記載価格は据え置き'
            '（同日の表内変動はトレカ外のPokemon GO Plus+ 9,500→8,000のみ）。')
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 15:25にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得し、全件据え置き'
            '（15:19検知分の差分ゼロ）。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
