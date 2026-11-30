#!/usr/bin/env python3
"""2026-11-30 愛知カードショップのシングル買取表 大幅拡充。

取得元（すべて実データ・目視照合済み）
  トレカキャンプ大須  X @Torecacamp_buy 11/30 14:16 M7買取表（MUR/SR/SAR全種）
                      https://x.com/Torecacamp_buy/status/2127270536845926834
                      MEGAシリーズSAR一覧 11/29 https://x.com/Torecacamp_buy/status/2126987179897569383
  晴れる屋2 大須店   公式買取リスト（2026/11/30 11:11更新・MEGAシリーズ518件）を価格の高い順に取得
                      https://www.hareruya2.com/pages/buying-list?series_name=mega
                      M7買取表画像 11/30 12:50 https://x.com/hareruya2osu/status/2127249025334386834
  GIRAFULL名古屋大須 X @GIRAFULL_nagoya 11/30 12:22 WANTED買取表画像5枚（MUR/SAR/SR/AR/RR全種）
                      https://x.com/GIRAFULL_nagoya/status/2127241814352798037
  竜星の嵐 名古屋店   X @card_arashi_n 11/29 ハドウシーカー買取表（テキスト）
                      https://x.com/card_arashi_n/status/2126846601918574884
                      MUR/SAR高価買取表 11/28 https://x.com/card_arashi_n/status/2126575405750784421
  トレカプラザ55       X @tp_evolution 11/27 M7買取 https://x.com/tp_evolution/status/2126179287615279173
  大須アメ横店        11/28 更新 https://x.com/tp_evolution/status/2126485879363686866
  プレイズ（3店）      お宝創庫グループ本部POS（2026-11-30 17:21 時点・状態A） https://www.otakarasouko.com/traca_kaitori/
  既存分             AMTAF 11/29 https://x.com/AMTAF_SHOP_2/status/2126872414319697979
                      KoDuckYa 11/27 https://x.com/KoDuckYa/status/2126188497656791187
"""
import json, pathlib, datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
ASOF = '2026-11-30'
NOW = '2026-11-30T17:40:00+09:00'

SRC = {
    'torecamp':  ('https://x.com/Torecacamp_buy/status/2127270536845926834', 'トレキャン X買取表 11/30 14:16'),
    'torecamp27': ('https://x.com/Torecacamp_buy/status/2126987179897569383', 'トレキャン X MEGAシリーズSAR買取 11/29'),
    'hareruya2': ('https://www.hareruya2.com/pages/buying-list?series_name=mega', '晴れる屋2 公式ポケカ買取リスト（11/30 11:11更新）'),
    'girafull':  ('https://x.com/GIRAFULL_nagoya/status/2127241814352798037', 'GIRAFULL名古屋大須 X買取表 11/30 12:22'),
    'playze':    ('https://www.otakarasouko.com/traca_kaitori/', 'お宝創庫グループ本部POS価格（状態A・全店共通）'),
    'amtaf':     ('https://x.com/AMTAF_SHOP_2/status/2126872414319697979', 'アムタフ名古屋大須 X買取表画像 11/29'),
    'arashi':    ('https://x.com/card_arashi_n/status/2126846601918574884', '竜星の嵐名古屋 Xハドウシーカー買取表 11/29'),
    'arashi28':  ('https://x.com/card_arashi_n/status/2126575405750784421', '竜星の嵐名古屋 X MUR/SAR高価買取表 11/28'),
    'torepla':   ('https://x.com/tp_evolution/status/2126485879363686866', 'トレプラ大須アメ横 X新弾WANTED 11/27-28'),
    'koduckya':  ('https://x.com/KoDuckYa/status/2126188497656791187', 'コダック屋 Xシングル買取表 11/27'),
}
ASOF_OF = {
    'torecamp': ASOF, 'torecamp27': '2026-11-29', 'hareruya2': ASOF, 'girafull': ASOF,
    'playze': ASOF, 'amtaf': '2026-11-29', 'arashi': '2026-11-29', 'arashi28': '2026-11-28',
    'torepla': '2026-11-28', 'koduckya': '2026-11-27',
}
PLAYZE_STORES = ['playze_osu', 'playze_horita', 'playze_meieki']
SRC_STORE = {'torecamp27': 'torecamp', 'arashi28': 'arashi'}


def offer(store, price, src_key, note='', cond=None):
    url, label = SRC[src_key]
    o = {'storeId': store, 'type': 'buy', 'price': int(price), 'asOf': ASOF_OF[src_key],
         'source': 'actual', 'sourceUrl': url}
    if cond:
        o['cond'] = cond
    o['note'] = (label + ('／' + note if note else ''))
    return o


def offers_for(table, note=''):
    """table: {src_key: price} を offers に。playze は3店舗に展開。"""
    out = []
    for key, price in table.items():
        if price is None:
            continue
        if key == 'playze':
            for sid in PLAYZE_STORES:
                out.append(offer(sid, price, key, note))
        else:
            out.append(offer(SRC_STORE.get(key, key), price, key, note))
    return out


# ---------------- 店舗 ----------------
new_stores = [
    {
        'id': 'girafull',
        'name': 'トレカ専門店 GIRAFULL 名古屋大須店',
        'short': 'GIRAFULL大須',
        'area': '大須',
        'address': '名古屋市中区大須3-11-29 ハユネ山田 1F',
        'hours': '平日 12:00-20:00 / 土日祝 10:00-20:00（不定休）',
        'tel': '052-243-2652',
        'x': 'GIRAFULL_nagoya',
        'xBuy': 'GIRAFULL_nagoya',
        'games': ['pokeca'],
        'lastChecked': ASOF,
        'note': ('2025年4月オープンのトレカ専門店（旧フルコンプ大須からリニューアル）。'
                 '買取表はXで「WANTED」形式の画像（1枚ずつ／3×3の一覧）で更新し、11/30はハドウシーカーのMUR・SAR・SR・AR・RRを全種掲載。'
                 '旧裏・ADV・eカードの高価買取表も投稿している。'),
        'sourceType': 'actual',
        'methods': ['店頭買取'],
        'areaKey': '大須',
    },
    {
        'id': 'arashi',
        'name': '竜星の嵐 名古屋店',
        'short': '竜星名古屋',
        'area': '名駅（名古屋駅 徒歩4分）',
        'address': '名古屋市中村区椿町21-5 桜木ビル 3F・5F',
        'hours': '平日 12:00-22:00 / 土日祝 10:00-22:00（不定休）',
        'tel': '052-414-5664',
        'x': 'card_arashi_n',
        'xBuy': 'card_arashi_n',
        'games': ['pokeca'],
        'lastChecked': ASOF,
        'note': ('名駅エリア最大150席のTCG専門店。ポケカはXのテキスト買取表で高価買取を告知（11/29ハドウシーカー、11/28 MUR/SAR）。'
                 '11/29のハドウシーカーはMUR¥40,000・SAR¥8,000・SR¥1,000・RR¥300で、名古屋の店頭では最高値クラス。'),
        'sourceType': 'actual',
        'methods': ['店頭買取'],
        'areaKey': '名駅',
    },
    {
        'id': 'torepla',
        'name': 'トレカプラザ55 大須アメ横店',
        'short': 'トレプラ大須',
        'area': '大須（上前津駅 徒歩4分）',
        'address': '名古屋市中区大須3-30-86 第1アメ横ビル 2F',
        'hours': '10:00-20:00（年4回休館日あり）',
        'tel': '052-211-7522',
        'x': 'tp_evolution',
        'xBuy': 'tp_evolution',
        'games': ['pokeca'],
        'lastChecked': ASOF,
        'note': ('130席のデュエルスペースを持つトレカ専門店。ポケカはXで「新弾WANTED」として強化買取カードを随時投稿。'
                 '11/27にハドウシーカーMUR¥30,000、11/28にSAR¥7,000を告知。表は対象カードを絞った投稿のため、掲載カードは少なめ。'),
        'sourceType': 'actual',
        'methods': ['店頭買取'],
        'areaKey': '大須',
    },
]
have = {s['id'] for s in d['stores']}
for s in new_stores:
    if s['id'] not in have:
        d['stores'].append(s)
for s in d['stores']:
    if s['id'] in ('torecamp', 'hareruya2', 'amtaf', 'koduckya', 'clabo_osu', 'playze_osu'):
        s['lastChecked'] = ASOF

# ---------------- 新規カード ----------------
M7 = 'M7 ハドウシーカー'
M6 = 'M6 ストームエメラルダ'
M5 = 'M5 アビスアイ'
M2A = 'M2a メガドリームex'
M1L = 'M1L メガブレイブ'
M1S = 'M1S メガシンフォニア'
M6A = 'M6a 30th CELEBRATION'

new_cards = {
    # --- M7（ハドウシーカー）追加分 ---
    'm7-lucario-rr': dict(name='メガルカリオZex', set=M7, code='M7 057/078', rarity='RR', table={
        'hareruya2': 500, 'girafull': 300, 'playze': 300, 'arashi': 300}),
    # --- M6 ストームエメラルダ ---
    'm6-rayquaza-mur': dict(name='メガレックウザex', set=M6, code='M6 113/076', rarity='MUR', table={
        'hareruya2': 40000, 'playze': 40000, 'arashi28': 60000}),
    'm6-rayquaza-sar': dict(name='メガレックウザex', set=M6, code='M6 110/076', rarity='SAR', table={
        'hareruya2': 16000, 'playze': 12000, 'torecamp27': 20000}),
    'm6-raikou-sar': dict(name='ライコウex', set=M6, code='M6 108/076', rarity='SAR', table={
        'hareruya2': 2900, 'playze': 1500, 'torecamp27': 3000}),
    'm6-higana-sar': dict(name='ヒガナの信頼', set=M6, code='M6 112/076', rarity='SAR', table={
        'hareruya2': 850, 'playze': 500, 'torecamp27': 500}),
    # --- M5 アビスアイ ---
    'm5-darkrai-mur': dict(name='メガダークライex', set=M5, code='M5 118/081', rarity='MUR', table={
        'hareruya2': 25000, 'playze': 20000, 'arashi28': 30000}),
    'm5-darkrai-sar': dict(name='メガダークライex', set=M5, code='M5 114/081', rarity='SAR', table={
        'hareruya2': 9500, 'playze': 11000, 'torecamp27': 10000}),
    'm5-muku-sar': dict(name='ムク', set=M5, code='M5 117/081', rarity='SAR', table={
        'hareruya2': 2400, 'playze': 2000}),
    'm5-morpeko-sar': dict(name='モルペコex', set=M5, code='M5 115/081', rarity='SAR', table={
        'hareruya2': 2500, 'playze': 1200, 'torecamp27': 2000}),
    'm5-zeraora-sar': dict(name='メガゼラオラex', set=M5, code='M5 112/081', rarity='SAR', table={
        'hareruya2': 1300, 'playze': 1000, 'torecamp27': 1500}),
    'm5-chandelier-sar': dict(name='メガシャンデラex', set=M5, code='M5 113/081', rarity='SAR', table={
        'playze': 700, 'torecamp27': 1200}),
    # --- M2a メガドリームex ---
    'm2a-gengar-sar': dict(name='メガゲンガーex', set=M2A, code='M2a 240/193', rarity='SAR', table={
        'hareruya2': 28000, 'playze': 25000, 'torecamp27': 28000}),
    'm2a-pikachu-sar': dict(name='ピカチュウex', set=M2A, code='M2a 234/193', rarity='SAR', table={
        'hareruya2': 16000, 'playze': 13000, 'torecamp27': 17000}),
    'm2a-dragonite-mur': dict(name='メガカイリューex', set=M2A, code='M2a 250/193', rarity='MUR', table={
        'hareruya2': 14000, 'playze': 12000}),
    'm2a-dragonite-sar': dict(name='メガカイリューex', set=M2A, code='M2a 246/193', rarity='SAR', table={
        'hareruya2': 14000, 'playze': 11000, 'torecamp27': 14000}),
    'm2a-rocket-mewtwo-sar': dict(name='ロケット団のミュウツーex', set=M2A, code='M2a 237/193', rarity='SAR', table={
        'hareruya2': 7200, 'playze': 6000, 'torecamp27': 7500}),
    'm2a-zoroark-sar': dict(name='Nのゾロアークex', set=M2A, code='M2a 242/193', rarity='SAR', table={
        'hareruya2': 4200, 'playze': 3000, 'torecamp27': 4800}),
    'm2a-harabarie-sar': dict(name='ナンジャモのハラバリーex', set=M2A, code='M2a 236/193', rarity='SAR', table={
        'hareruya2': 2200, 'playze': 2000, 'torecamp27': 1500}),
    # --- M1L メガブレイブ / M1S メガシンフォニア ---
    'm1l-lucario-mur': dict(name='メガルカリオex', set=M1L, code='M1L 092/063', rarity='MUR', table={
        'hareruya2': 27000, 'playze': 25000, 'arashi28': 35000}),
    'm1l-lillie-sar': dict(name='リーリエの決心', set=M1L, code='M1L 091/063', rarity='SAR', table={
        'hareruya2': 9500, 'playze': 8000}),
    'm1s-gardevoir-mur': dict(name='メガサーナイトex', set=M1S, code='M1S 092/063', rarity='MUR', table={
        'hareruya2': 25000, 'playze': 22000, 'arashi28': 35000}),
    'm1s-gardevoir-sar': dict(name='メガサーナイトex', set=M1S, code='M1S 087/063', rarity='SAR', table={
        'hareruya2': 6200, 'playze': 5000, 'torecamp27': 6500}),
    # --- M6a 30th CELEBRATION ---
    'm6a-lugia': dict(name='ルギア（クリスタルタイプ）', set=M6A, code='M6a 142/103', rarity='-', table={
        'hareruya2': 17000, 'playze': 16000, 'torecamp27': 14000}),
}

# ---------------- 既存カードのM7価格（7店舗比較に拡充） ----------------
M7_UPDATE = {
    'mega-lucario-mur':  {'torecamp': 35000, 'hareruya2': 38000, 'girafull': 35000, 'playze': 30000,
                          'amtaf': 40000, 'arashi': 40000, 'torepla': 30000, 'koduckya': 35000},
    'mega-lucario-sar':  {'torecamp': 8500, 'hareruya2': 10000, 'girafull': 7500, 'playze': 6000,
                          'amtaf': 8000, 'arashi': 8000, 'torepla': 7000},
    'mega-absol-sar':    {'torecamp': 3500, 'hareruya2': 4500, 'girafull': 3500, 'playze': 3000,
                          'amtaf': 4000, 'arashi': 3500},
    'mega-garchomp-sar': {'torecamp': 3500, 'hareruya2': 4600, 'girafull': 3500, 'playze': 2500,
                          'arashi': 4000},
    'koruni-sar':        {'torecamp': 2400, 'hareruya2': 3200, 'girafull': 2000, 'playze': 2000},
    'maxi-sar':          {'torecamp': 1700, 'hareruya2': 2300, 'girafull': 1800, 'playze': 1200},
    'symbola-sar':       {'torecamp': 800, 'hareruya2': 1000, 'girafull': 700, 'playze': 500},
    'mega-lucario-sr':   {'torecamp': 1300, 'hareruya2': 1500, 'girafull': 1500, 'playze': 800,
                          'amtaf': 1500, 'arashi': 1000},
    'telepath-energy-sr': {'torecamp': 800, 'hareruya2': 700, 'girafull': 700, 'playze': 500, 'arashi': 800},
    'koruni-sr':         {'torecamp': 700, 'hareruya2': 800, 'girafull': 500, 'playze': 500},
    'mega-absol-sr':     {'torecamp': 600, 'hareruya2': 800, 'girafull': 800, 'playze': 400, 'arashi': 1000},
    'mega-garchomp-sr':  {'torecamp': 600, 'hareruya2': 600, 'girafull': 500, 'playze': 300, 'arashi': 400},
    'blastoise-ar':      {'torecamp': 700, 'hareruya2': 800, 'girafull': 700, 'playze': 400, 'amtaf': 1000},
    'ninetales-ar':      {'torecamp': 300, 'hareruya2': 150, 'girafull': 200, 'playze': 200, 'amtaf': 300},
    'riolu-ar':          {'torecamp': 300, 'hareruya2': 200, 'girafull': 200, 'playze': 150, 'amtaf': 300},
    'regigigas-ar':      {'torecamp': 200, 'hareruya2': 50, 'girafull': 200, 'playze': 100, 'amtaf': 300},
}

# ---------------- 既存高額カードの追加店舗 ----------------
EXTRA = {
    'mega-charizard-x-mur': {'hareruya2': 100000, 'arashi28': 100000},
    'mega-charizard-x-sar': {'hareruya2': 64000, 'torecamp27': 65000},
    'mega-charizard-y-mur': {'playze': 300000, 'arashi28': 350000},
    'pikachu-ex-sar':       {'hareruya2': 76000, 'playze': 70000, 'arashi28': 80000, 'torecamp27': 80000},
    'mega-diancie-sar':     {'hareruya2': 1100, 'torecamp27': 1400},
}
FIX = {
    'mega-charizard-x-mur': ('M2 インフェルノX', 'M2 116/080'),
    'mega-charizard-x-sar': ('M2 インフェルノX', 'M2 110/080'),
    'mega-charizard-y-mur': ('スタートデッキ100 バトルコレクション', 'MC 766/742'),
    'pikachu-ex-sar': ('スタートデッキ100 バトルコレクション', 'MC 764/742'),
    'mega-diancie-sar': ('M2a メガドリームex', 'M2a 238/193'),
    'matsuba-sar': ('SV5K ワイルドフォース', 'SV5K 097/071'),
    'zeiyu-sar': ('SV6 変幻の仮面', 'SV6 130/101'),
}

cards_by_id = {c['id']: c for c in d['cards']}


def strip_offers(card, store_ids):
    card['offers'] = [o for o in card['offers'] if o['storeId'] not in store_ids]


def add_offers(card, offs):
    seen = {(o['storeId'], o['type']) for o in card['offers']}
    for o in offs:
        if (o['storeId'], o['type']) in seen:
            # 同一店舗は新しい asOf を優先して置き換え
            card['offers'] = [x for x in card['offers'] if not (x['storeId'] == o['storeId'] and x['type'] == o['type'])]
        card['offers'].append(o)


# M7既存カード：全店の買取を新データで置き換え
for cid, table in M7_UPDATE.items():
    card = cards_by_id[cid]
    strip_offers(card, {'torecamp', 'hareruya2', 'girafull', 'playze_osu', 'playze_horita', 'playze_meieki',
                        'amtaf', 'arashi', 'torepla', 'koduckya'})
    add_offers(card, offers_for(table, note=f"{card['code']} {card['rarity']}"))

# 新規カード
for cid, spec in new_cards.items():
    if cid in cards_by_id:
        continue
    card = {
        'id': cid, 'game': 'pokeca', 'name': spec['name'], 'set': spec['set'],
        'code': spec['code'], 'rarity': spec['rarity'],
        'image': f'./assets/cards/{cid}.jpg',
        'mercariPrice': None, 'snkrdunkPrice': None,
        'marketMeta': {'mercariAsOf': None, 'snkrdunkAsOf': None, 'note': ''},
        'offers': [],
    }
    card['offers'] = offers_for(spec['table'], note=f"{spec['code']} {spec['rarity']}")
    d['cards'].append(card)
    cards_by_id[cid] = card

# 既存カードの価格追加・型番補正
for cid, table in EXTRA.items():
    add_offers(cards_by_id[cid], offers_for(table))
for cid, (setname, code) in FIX.items():
    if cid in cards_by_id:
        cards_by_id[cid]['set'] = setname
        cards_by_id[cid]['code'] = code

# ---------------- 最新弾ショートカット ----------------
# 新セットの発売日が未確認のため latestSets は既存のM7のみ据え置く（検索タブのセット絞り込みには自動で出る）

# ---------------- meta ----------------
d['meta']['version'] = '0.8.0'
d['meta']['updatedAt'] = NOW
d['meta']['sources'] = list(dict.fromkeys(d['meta']['sources'] + [
    '晴れる屋2 大須店 公式ポケカ買取リスト MEGAシリーズ518件（更新日時 2026/11/30 11:11・買取価格が高い順に取得／https://www.hareruya2.com/pages/buying-list?series_name=mega）',
    '晴れる屋2 大須店 X @hareruya2osu 11/30 12:50 ハドウシーカー買取表画像（https://x.com/hareruya2osu/status/2127249025334386834）',
    'GIRAFULL 名古屋大須店 X @GIRAFULL_nagoya 11/30 12:22 ポケカWANTED買取表5枚（MUR/SAR/SR/AR/RR全種／https://x.com/GIRAFULL_nagoya/status/2127241814352798037）',
    '竜星の嵐 名古屋店 X @card_arashi_n 11/29 ハドウシーカー買取表（MUR 40,000／SAR 8,000／SR 1,000／RR 300・https://x.com/card_arashi_n/status/2126846601918574884）と11/28 MUR/SAR高価買取表（https://x.com/card_arashi_n/status/2126575405750784421）',
    'トレカプラザ55 大須アメ横店 X @tp_evolution 11/27 ハドウシーカー買取（MUR 30,000）・11/28 新弾WANTED（SAR 7,000）（https://x.com/tp_evolution/status/2126179287615279173）',
    'トレカキャンプ大須 X @Torecacamp_buy 11/30 14:16 ハドウシーカー買取表（MUR/SR/SAR/AR／https://x.com/Torecacamp_buy/status/2127270536845926834）',
    'トレカキャンプ大須 X @Torecacamp_buy 11/29 MEGAシリーズ ポケモンSAR買取更新（https://x.com/Torecacamp_buy/status/2126987179897569383）',
    'プレイズ（お宝創庫グループ）シングル買取価格検索 本部POS価格（2026-11-30 17:21 時点・状態A・https://www.otakarasouko.com/traca_kaitori/）',
]))

d['meta']['notices'] = ([{
    'date': '2026-11-30',
    'shop': '愛知の店頭シングル拡充',
    'game': 'pokeca',
    'storeId': '',
    'title': '愛知のカードショップ シングル買取を大幅拡充🎴（新店3＋既存店7）',
    'body': ('GIRAFULL名古屋大須・竜星の嵐名古屋（名駅）・トレカプラザ55大須アメ横を新たに追加し、'
             'トレカキャンプ大須・晴れる屋2大須・プレイズ3店・アムタフ・コダック屋のハドウシーカー買取を11/30最新表に更新。'
             'メガルカリオZex MURは名古屋8店で比較でき、最高はアムタフ／竜星の¥40,000、最低はプレイズ・トレプラの¥30,000（差¥10,000）。'
             'あわせてストームエメラルダ・アビスアイ・メガドリームex・メガブレイブ・メガシンフォニア・30thの主要SAR/MUR 23枚を追加しました。'),
}, {
    'date': '2026-11-30',
    'shop': '晴れる屋2 大須店',
    'game': 'pokeca',
    'storeId': 'hareruya2',
    'title': '晴れる屋2大須 公式買取リスト（11/30 11:11更新）を収録',
    'body': ('公式サイトのMEGAシリーズ買取リスト518件から、ハドウシーカー全種と直近弾の高額SAR/MURを収録。'
             'メガリザードンX MUR ¥100,000、ハドウシーカーはMUR ¥38,000・SAR メガルカリオZex ¥10,000で名古屋最高値。'),
}] + d['meta']['notices'])[:12]

P.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
print('cards', len(d['cards']), 'stores', len(d['stores']), 'offers',
      sum(len(c['offers']) for c in d['cards']))
