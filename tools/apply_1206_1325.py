import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-06'
NOW = '2026-12-06T14:20:00+09:00'
DRY = '--apply' not in sys.argv
changes = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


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
    return False


def add_offer(container, storeId, price, asOf, note, url, cond='sealed'):
    container['offers'].append({'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
                                'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note})
    added.append((container.get('name'), storeId, cond, price))


# ================= 買取EXPO 公式サイト（2026-12-06 13:33 JST 更新） =================
EU = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EN = '買取EXPO公式 買取価格一覧（2026-12-06 13:33 JST更新・大須店13:00-19:00受付中）'
EN_CLOSED = EN + '（シュリンク有は買取締切）'
expo = [
    ('hadou', 'sealed', 6300, EN), ('hadou', 'opened', 6000, EN),
    ('30th', 'sealed', 16800, EN), ('30th', 'opened', 16000, EN),
    ('megabrave', 'sealed', 6700, EN), ('megabrave', 'opened', 6000, EN),
    ('infernox', 'sealed', 12800, EN), ('infernox', 'opened', 11000, EN),
    ('terastal', 'sealed', 14300, EN), ('terastal', 'opened', 14100, EN),
    ('f151', 'sealed', 38000, EN), ('f151', 'opened', 36500, EN),
    ('supervolt', 'sealed', 23000, EN), ('supervolt', 'opened', 22500, EN),
    ('paradise', 'sealed', 14500, EN), ('paradise', 'opened', 14000, EN),
    ('blackbolt', 'sealed', 20500, EN_CLOSED), ('blackbolt', 'opened', 18500, EN),
    ('whiteflare', 'sealed', 19500, EN_CLOSED), ('whiteflare', 'opened', 18000, EN),
    ('rocket', 'sealed', 18200, EN), ('rocket', 'opened', 18000, EN),
    ('heatwave', 'sealed', 15700, EN), ('heatwave', 'opened', 15500, EN),
    ('munikis', 'sealed', 6800, EN_CLOSED), ('munikis', 'opened', 6300, EN),
    ('ninjaspinner', 'sealed', 6300, EN), ('ninjaspinner', 'opened', 6000, EN),
    ('abysseye', 'sealed', 6600, EN), ('abysseye', 'opened', 6200, EN),
    ('stormemerald', 'sealed', 6800, EN), ('stormemerald', 'opened', 6000, EN),
    ('megasymphonia', 'sealed', 6500, EN), ('megasymphonia', 'opened', 5700, EN),
    ('op18', 'sealed', 7100, EN), ('eb03', 'sealed', 10800, EN), ('eb05', 'sealed', 7400, EN),
    ('op17', 'sealed', 7600, EN), ('op16', 'sealed', 7400, EN), ('eb04', 'sealed', 13000, EN),
    ('eb02', 'sealed', 20000, EN), ('eb01', 'sealed', 18500, EN), ('op05', 'sealed', 33000, EN),
    ('op01', 'sealed', 25000, EN), ('prb01', 'sealed', 17600, EN), ('prb02', 'sealed', 8600, EN),
]
for bid, cond, price, note in expo:
    set_offer(box(bid), 'expo', price, TODAY, note, EU, cond)

# ================= ネクストジェン X 12/06 13:07 未開封BOX表 =================
NU = 'https://x.com/ko7kory/status/2129427540385435897'
NN = 'ネクストジェン X 12/06 13:07 ポケカ未開封BOX表（画像を原寸DL→目視照合・シュリンク有のみ）'
nextgen = {'hadou': 6600, '30th': 17500, 'megabrave': 6000, 'infernox': 13000, 'munikis': 6500,
           'ninjaspinner': 6200, 'abysseye': 6000, 'stormemerald': 6500, 'megasymphonia': 5800,
           'megadream': 9800}
for bid, price in nextgen.items():
    set_offer(box(bid), 'nextgen', price, TODAY, NN, NU)

NUO = 'https://x.com/ko7kory/status/2129431762195579130'
NNO = 'ネクストジェン X 12/06 13:17 ワンピBOX強化買取（画像を原寸DL→目視照合）'
set_offer(box('prb01'), 'nextgen', 18200, TODAY, NNO, NUO)
for bid, price in [('op16', 7400), ('eb05', 8100)]:
    if not set_offer(box(bid), 'nextgen', price, TODAY, NNO, NUO):
        add_offer(box(bid), 'nextgen', price, TODAY, NNO, NUO)

# ================= アムタフ名古屋大須 X 12/06 12時オープンBOX表 =================
AU = 'https://x.com/AMTAF_SHOP_2/status/2129408434747687046'
AN = 'アムタフ名古屋大須 X 12/06 12時オープンBOX表（画像3枚を原寸DL→目視照合）'
amtaf = [('hadou', 'sealed', 6300), ('hadou', 'opened', 5500),
         ('30th', 'sealed', 16500), ('30th', 'opened', 14500),
         ('stormemerald', 'sealed', 6300), ('stormemerald', 'opened', 5500),
         ('abysseye', 'sealed', 6000), ('abysseye', 'opened', 5000),
         ('ninjaspinner', 'sealed', 6000), ('ninjaspinner', 'opened', 5000),
         ('munikis', 'sealed', 6000), ('munikis', 'opened', 5000),
         ('megadream', 'sealed', 9200), ('megadream', 'opened', 8200),
         ('infernox', 'sealed', 13000), ('infernox', 'opened', 10000),
         ('megabrave', 'sealed', 6000), ('megabrave', 'opened', 5000),
         ('megasymphonia', 'sealed', 5500), ('megasymphonia', 'opened', 4700)]
for bid, cond, price in amtaf:
    set_offer(box(bid), 'amtaf', price, TODAY, AN, AU, cond)
set_offer(box('op17'), 'amtaf', 7000, TODAY, AN, AU, 'sealed')

# ================= KoDuckYa 大須 X 12/06 BOX減額なし表 =================
KU = 'https://x.com/KoDuckYa'
KN = 'KoDuckYa大須 X 12/06 12時台「BOX強化買取」BOX減額なし表（画像2枚を原寸DL→絵柄・価格を目視照合）'
koduck = {'hadou': 6200, '30th': 16000, 'megabrave': 5800, 'infernox': 11800, 'terastal': 13000,
          'f151': 31500, 'supervolt': 20000, 'paradise': 13500, 'blackbolt': 18000,
          'whiteflare': 18000, 'rocket': 17000, 'heatwave': 15000, 'munikis': 6000,
          'ninjaspinner': 6000, 'abysseye': 5800, 'stormemerald': 6200, 'megasymphonia': 5800,
          'megadream': 9300}
for bid, price in koduck.items():
    set_offer(box(bid), 'koduckya', price, TODAY, KN, KU, 'sealed')

# ================= meta =================
SRC = [
    '買取EXPO 公式サイト 買取価格一覧 最終更新 2026-12-06 13:33 JST（catalog API・大須店13:00-19:00受付中。ハドウシーカー7,100→6,300／シュリ無6,600→6,000、30th17,500→16,800、ストームエメラルダ7,200→6,800／シュリ無据え置き、アビスアイ6,800→6,600・シュリ無6,100→6,200、インフェルノX12,800・シュリ無12,300→11,000、メガブレイブ6,500→6,700、メガシンフォニアのシュリ無5,800→5,700、OP-18 7,000→7,100、EB-03 10,200→10,800、EB-05 7,500→7,400、PRB-01 17,500→17,600。ムニキスゼロ・ブラックボルト・ホワイトフレアのシュリ有は買取締切／https://kaitori-expo.com/expo-build/cms/buyback/）',
    'ネクストジェン X @ko7kory 12/06 13:07 ポケカ未開封BOX表（画像を原寸DL→目視照合：ハドウシーカー6,800→6,600・30th17,200→17,500・ストームエメラルダ6,400→6,500・アビスアイ5,800→6,000・インフェルノX13,300→13,000・メガドリームex9,500→9,800／ニンジャスピナー6,200・ムニキスゼロ6,500・メガブレイブ6,000・メガシンフォニア5,800は据え置き／https://x.com/ko7kory/status/2129427540385435897）。13:17のワンピ強化でOP-16 7,400・EB-05 8,100を初登録、PRB-01 18,200据え置き（https://x.com/ko7kory/status/2129431762195579130）',
    'アムタフ名古屋大須 X @AMTAF_SHOP_2 12/06 12時オープンBOX表（画像3枚を原寸DL→目視照合：ハドウシーカー6,700→6,300／シュリ無6,000→5,500、ストームエメラルダ6,000→6,300／シュリ無5,000→5,500、メガブレイブのシュリ無5,200→5,000、OP-17 6,500→7,000／30th16,500・14,500、アビスアイ6,000・5,000、ニンジャスピナー6,000・5,000、ムニキスゼロ6,000・5,000、メガドリームex9,200・8,200、インフェルノX13,000・10,000、メガシンフォニア5,500・4,700は据え置き／https://x.com/AMTAF_SHOP_2/status/2129408434747687046）',
    'KoDuckYa大須 X @KoDuckYa 12/06「BOX強化買取」BOX減額なし表（画像2枚を原寸DL→絵柄・価格を目視照合：ハドウシーカー6,300→6,200、ストームエメラルダ6,100→6,200、アビスアイ5,600→5,800、ニンジャスピナー5,800→6,000、ムニキスゼロ5,800→6,000、メガブレイブ6,000→5,800、メガシンフォニア6,000→5,800／30th16,000・インフェルノX11,800・テラスタルフェス13,000・151 31,500・超電ブレイカー20,000・楽園ドラゴーナ13,500・ブラックボルト18,000・ホワイトフレア18,000・ロケット団17,000・熱風15,000・メガドリームex9,300は据え置き／https://x.com/KoDuckYa）',
    'シンソク 公式 郵送買取価格一覧（2026-12-06 13:33時点・状態S・13:25枠で再取得。ポケカは30th17,100・151 39,000・ハドウシーカー6,600・メガドリームex10,200・テラスタルフェス14,600ほか全種据え置き、ワンピもOP-05 38,100・OP-01 28,700・EB-03 10,600ほか据え置き／https://shinsoku-tcg.com/yuso-kaitori）',
    '買取ひよこ X @kaitorihiyoko 12/06 13:40時点で当日の「本日の買取価格」は未投稿（最新は12/05 15:41の価格更新ポスト）→12/05値のまま据え置き',
    'トレカキャンプ 買取情報 X @Torecacamp_buy 12/06 13:40時点で未開封BOX表は未投稿（2時間前のPSA10買取表のみ）→据え置き',
    'おたちゅう。秋葉原5号店 ポケカBOX買取表（2026年12月4日付・行更新12/5。12/06 13:45時点で12/6表は未投稿／https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/）',
    'カードラボ名古屋大須店 X @osu_clabo・トレカマスター大須 X @TCG_Master_Osu・トレカ専門店 GIRAFULL名古屋大須 @GIRAFULL_nagoya・竜星の嵐名古屋 @card_arashi_n は12/06午前（10:43〜10:05）時点で当日のポケカBOX表の新規投稿なし（昼は各店14時台の投稿が多く、次の14:35枠で追う）',
]
d['meta']['sources'] = SRC + d['meta']['sources']

d['meta']['notices'] = [
    {'date': '2026-12-06', 'shop': '13:25枠（EXPO・ネクストジェン・コダック屋・アムタフ）', 'game': 'pokeca', 'storeId': '',
     'title': '12/06昼：ハドウシーカーが6,200〜6,600へ下落／30thはネクストジェン17,500で最高値',
     'body': 'EXPOの13:33更新でハドウシーカーが7,100→6,300（シュリ無6,600→6,000）と大きく下がり、コダック屋も6,300→6,200、アムタフ6,700→6,300、ネクストジェン6,800→6,600。今日の最高はひよこの12/05値7,200のままです。30thはネクストジェンが17,200→17,500で今日の最高値、EXPOは17,500→16,800、コダック屋16,000据え置き。メガ系はアムタフ・コダック屋でメガブレイブ6,000→5,800〜6,000、メガシンフォニア6,000→5,800と弱含み。ストームエメラルダはアムタフ・コダック屋6,000台前半へ上げ、アビスアイもコダック屋5,600→5,800・アムタフ/ネクストジェン6,000へ。EXPOはムニキス・ブラックボルト・ホワイトフレアのシュリ有が買取締切になりました。'},
    {'date': '2026-12-06', 'shop': '13:25枠（ワンピース）', 'game': 'onepiece', 'storeId': '',
     'title': '12/06昼ワンピ：EXPO OP-18 7,100・EB-03 10,800へ／アムタフOP-17 7,000、ネクストジェンOP-16 7,400・EB-05 8,100を初登録',
     'body': 'EXPOはOP-18 7,000→7,100、EB-03 10,200→10,800、EB-05 7,500→7,400、PRB-01 17,500→17,600。アムタフはOP-17が6,500→7,000へ上がり、今日の最高値（EXPO7,600・シンソク7,100）。ネクストジェンは13:17のワンピ強化でOP-16 7,400とEB-05 8,100を出したのでアプリに初登録しました（OP-16はEXPO7,400と同値、EB-05はひよこ8,500に次ぐ2番手）。シンソクのワンピは全種据え置きです。'},
    {'date': '2026-12-06', 'shop': 'BOX表 未投稿の店', 'game': 'pokeca', 'storeId': '',
     'title': '12/06昼：ひよこ・トレカキャンプ・おたちゅうは当日表が未投稿のため据え置き',
     'body': '買取ひよこは13:40時点で12/06の「本日の買取価格」が出ておらず、最新は12/05 15:41版のままです（ハドウシーカー7,200が今日の最高値として残っています）。トレカキャンプはPSA10表のみ、おたちゅうはページが12/04付（行更新12/5）のまま。カードラボ・トレマス・GIRAFULL・竜星の嵐も午前中は新しい買取表の投稿がなく、14時台に出た分は14:35枠で反映します。'},
] + d['meta']['notices']

d['meta']['updatedAt'] = NOW

print('changes:', len(changes), 'added:', len(added))
for c in changes:
    print('  ', c)
for a in added:
    print('  ADD', a)

if not DRY:
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written', P)
else:
    print('DRY RUN (use --apply)')
