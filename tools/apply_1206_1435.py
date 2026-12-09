import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-06'
NOW = '2026-12-06T14:55:00+09:00'
DRY = '--apply' not in sys.argv
changes = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def card(cid):
    for c in d['cards']:
        if c['id'] == cid:
            return c
    raise KeyError(cid)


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


# ================= 買取サムライ X 12/06 14:00 本日の買取価格 =================
SU = 'https://x.com/kaitori_samurai/status/2129440828099805338'
SN = '買取サムライ X 12/06 14:00「12/6本日の買取価格です」BOX画像4枚（原寸DL→絵柄・型番・価格を目視照合）'
samurai = [
    ('hadou', 'sealed', 6600), ('hadou', 'opened', 6000),
    ('30th', 'sealed', 17200), ('30th', 'opened', 15000),
    ('stormemerald', 'sealed', 6800), ('stormemerald', 'opened', 5500),
    ('abysseye', 'sealed', 6400), ('abysseye', 'opened', 5600),
    ('ninjaspinner', 'sealed', 6300), ('ninjaspinner', 'opened', 5800),
    ('munikis', 'sealed', 6300), ('munikis', 'opened', 5800),
    ('megadream', 'sealed', 10000), ('megadream', 'opened', 8500),
    ('infernox', 'sealed', 12800), ('infernox', 'opened', 10000),
    ('megabrave', 'sealed', 6300), ('megabrave', 'opened', 5400),
    ('megasymphonia', 'sealed', 6300), ('megasymphonia', 'opened', 5400),
    ('blackbolt', 'sealed', 19000), ('blackbolt', 'opened', 16000),
    ('whiteflare', 'sealed', 18000), ('whiteflare', 'opened', 15500),
    ('rocket', 'sealed', 17500),
    ('heatwave', 'sealed', 16000), ('heatwave', 'opened', 12000),
    ('terastal', 'sealed', 14000), ('terastal', 'opened', 13000),
    ('f151', 'sealed', 35000), ('f151', 'opened', 30000),
    ('supervolt', 'sealed', 22000), ('supervolt', 'opened', 15000),
    ('paradise', 'sealed', 14500),
]
for bid, cond, price in samurai:
    set_offer(box(bid), 'samurai', price, TODAY, SN, SU, cond)
set_offer(box('op18'), 'samurai', 6600, TODAY, SN, SU, 'sealed')

# ================= 買取番長 X 12/06 14:02〜14:05 買取表 =================
BU = 'https://x.com/KaitoriBancho/status/2129442062428930345'
BN = '買取番長 X 12/06 14:05 ポケカBOX表（画像3枚を原寸DL→絵柄・価格を目視照合）'
bancho = [
    ('hadou', 'sealed', 6300), ('hadou', 'opened', 5500),
    ('stormemerald', 'sealed', 6600), ('stormemerald', 'opened', 5800),
    ('abysseye', 'sealed', 6300), ('abysseye', 'opened', 5500),
    ('ninjaspinner', 'sealed', 6300), ('ninjaspinner', 'opened', 5500),
    ('munikis', 'sealed', 6500), ('munikis', 'opened', 6200),
    ('infernox', 'sealed', 12800), ('infernox', 'opened', 9000),
    ('megabrave', 'sealed', 6300),
    ('megasymphonia', 'sealed', 6100),
    ('megadream', 'sealed', 9000), ('megadream', 'opened', 8500),
    ('blackbolt', 'sealed', 20000), ('blackbolt', 'opened', 15000),
    ('whiteflare', 'sealed', 19500), ('whiteflare', 'opened', 14500),
    ('heatwave', 'sealed', 16000), ('heatwave', 'opened', 12000),
    ('rocket', 'sealed', 19000), ('rocket', 'opened', 14500),
    ('terastal', 'sealed', 14000), ('terastal', 'opened', 11500),
    ('supervolt', 'sealed', 24000), ('supervolt', 'opened', 16000),
    ('paradise', 'sealed', 14500), ('paradise', 'opened', 10000),
]
for bid, cond, price in bancho:
    set_offer(box(bid), 'bancho', price, TODAY, BN, BU, cond)
# 30th CELEBRATION（14:05の単独ポスト）／ワンピ（14:04・14:02の各ポスト）
BU30 = 'https://x.com/KaitoriBancho/status/2129442180020555977'
BN30 = '買取番長 X 12/06 14:05 30th CELEBRATION買取（規定数集まり次第終了）'
set_offer(box('30th'), 'bancho', 17000, TODAY, BN30, BU30, 'sealed')
set_offer(box('30th'), 'bancho', 16000, TODAY, BN30, BU30, 'opened')
BUOP = 'https://x.com/KaitoriBancho/status/2129441809327940046'
BNOP = '買取番長 X 12/06 14:04 ワンピース買取表（OP-18 未開封BOX）'
set_offer(box('op18'), 'bancho', 7100, TODAY, BNOP, BUOP, 'sealed')
BUOP2 = 'https://x.com/KaitoriBancho/status/2129441403512263136'
BNOP2 = '買取番長 X 12/06 14:02 OP-17・EB-05 超強化買取'
set_offer(box('op17'), 'bancho', 7600, TODAY, BNOP2, BUOP2, 'sealed')
set_offer(box('eb05'), 'bancho', 7600, TODAY, BNOP2, BUOP2, 'sealed')

# ================= GIRAFULL 名古屋大須 X 12/06 14:13 ポケカ高価買取 =================
GU = 'https://x.com/GIRAFULL_nagoya/status/2129444197501694390'
GN = 'GIRAFULL名古屋大須 X 12/06 14:13 ポケカ高価買取 メガガブリアスZex SR[098/078]（画像を原寸DL→カード絵柄・型番を目視照合）'
set_offer(card('mega-garchomp-sr'), 'girafull', 800, TODAY, GN, GU)

# ================= 竜星の嵐 名古屋 X 12/05 21:41 ポケカ高価買取表（未反映だった12/5更新版） =================
AU_ = 'https://x.com/card_arashi_n/status/2129194504699969619'
AN_ = '竜星の嵐名古屋 X 12/05 21:41「12/5更新」ポケカ高価買取表（画像を原寸DL→カード絵柄・型番を目視照合）'
arashi = [('mega-lucario-sar', 10000), ('mega-lucario-sr', 1800),
          ('m7-lucario-rr', 600), ('mega-absol-sr', 500), ('telepath-energy-sr', 700)]
for cid, price in arashi:
    set_offer(card(cid), 'arashi', price, '2026-12-05', AN_, AU_)

# ================= 買取EXPO 公式サイト 2026-12-06 14:46 再取得 =================
EU = 'https://kaitori-expo.com/expo-build/cms/buyback/'
EN = '買取EXPO公式 買取価格一覧（2026-12-06 14:46 JST更新・大須店13:00-19:00受付中）'
set_offer(box('megadream'), 'expo', 10000, TODAY, EN, EU, 'sealed')
set_offer(box('megadream'), 'expo', 9000, TODAY, EN, EU, 'opened')
set_offer(box('heatwave'), 'expo', 15700, TODAY, EN + '（シュリンク無は15,200）', EU, 'sealed')
set_offer(box('heatwave'), 'expo', 15200, TODAY, EN + '（シュリンク無は15,200）', EU, 'opened')

# ================= meta =================
SRC = [
    '買取EXPO 公式サイト 買取価格一覧 最終更新 2026-12-06 14:46 JST（14:35枠で再確認・大須店13:00-19:00受付中。ハドウシーカー6,300／6,000・30th16,800／16,000・ストームエメラルダ6,800／6,000・アビスアイ6,600／6,200・ニンジャスピナー6,300／6,000・151 38,000／36,500は据え置き、メガドリームex9,700→10,000／8,800→9,000、熱風のアリーナのシュリ無15,500→15,200。OP-01 25,000・OP-05 33,000・OP-16 7,400・OP-17 7,600・OP-18 7,100・EB-01 18,500・EB-02 20,000・EB-03 10,800・EB-04 13,000・EB-05 7,400・PRB-01 17,600・PRB-02 8,600は据え置き／https://kaitori-expo.com/expo-build/cms/buyback/）',
    '買取サムライ X @kaitori_samurai 12/06 14:00「12/6本日の買取価格です」（BOX画像4枚を原寸DL→絵柄・型番・価格を目視照合：ハドウシーカー6,800→6,600／シュリ無6,200→6,000、アビスアイ6,500→6,400／6,600据え置き、151のシュリ無32,000→30,000（シュリ有35,000据え置き）／30th17,200・15,000、ストームエメラルダ6,800・5,500、ニンジャスピナー6,300・5,800、ムニキスゼロ6,300・5,800、メガドリームex10,000・8,500、インフェルノX12,800・10,000、メガブレイブ6,300・5,400、メガシンフォニア6,300・5,400、ブラックボルト19,000・16,000、ホワイトフレア18,000・15,500、ロケット団17,500、熱風16,000・12,000、テラスタルフェス14,000・13,000、超電ブレイカー22,000・15,000、楽園ドラゴーナ14,500、OP-18 6,600は据え置き／https://x.com/kaitori_samurai/status/2129440828099805338）',
    '買取番長 X @KaitoriBancho 12/06 14:02〜14:05の各買取表（画像を原寸DL→絵柄・価格を目視照合：ハドウシーカー6,800→6,300／シュリ無6,200→5,500、ストームエメラルダ6,800→6,600、アビスアイ6,500→6,300、インフェルノX13,000→12,800、メガブレイブ6,500→6,300（シュリ無は買取なし）、メガシンフォニア6,300→6,100、超電ブレイカー25,200→24,000、30thのシュリ無15,800→16,000（シュリ有17,000据え置き）／ニンジャスピナー6,300・5,500、ムニキスゼロ6,500・6,200、メガドリームex9,000・8,500、ブラックボルト20,000・15,000、ホワイトフレア19,500・14,500、熱風16,000・12,000、ロケット団19,000・14,500、テラスタルフェス14,000・11,500、楽園ドラゴーナ14,500・10,000は据え置き／OP-18 7,000→7,100、OP-17 7,600・EB-05 7,600据え置き／https://x.com/KaitoriBancho/status/2129442062428930345 ・https://x.com/KaitoriBancho/status/2129442180020555977 ・https://x.com/KaitoriBancho/status/2129441809327940046 ・https://x.com/KaitoriBancho/status/2129441403512263136）',
    'GIRAFULL名古屋大須 X @GIRAFULL_nagoya 12/06 14:13 ポケカ高価買取（画像を原寸DL→カード絵柄「メガガブリアスZex SR」を目視照合：メガガブリアスZex SR 600→800。同日13:25の汎用デッキパーツ表のリオル[でんこうせっか]1,000・リオル[パンチ]800・ダイゴのメタグロスex500・ノコッチ150・ロケット団のラムダ200は別カード（ARリオル等）のため反映せず／https://x.com/GIRAFULL_nagoya/status/2129444197501694390）',
    '竜星の嵐 名古屋店 X @card_arashi_n 12/05 21:41「ポケカ高価買取表 12/5更新版」（未反映だったため今回反映。画像を原寸DL→カード絵柄・型番を目視照合：メガルカリオZex SAR110/078 8,000→10,000、SR096/078 1,000→1,800、RR057/078 300→600、メガアブソルZex SR093/078 1,000→500、テレパス超エネルギーSR105/078 800→700。リオル[でんこうせっか]800・リオル[パンチ]700・メガアブソルZex RR50・マシマシラ20は登録カードと別仕様のため見送り。12/06はポケカの新規投稿なし／https://x.com/card_arashi_n/status/2129194504699969619）',
    'アムタフ名古屋大須 X @AMTAF_SHOP_2 12/06は12時オープンBOX表（13:25枠で反映済み）以降、14:45時点でポケカBOX表の追加投稿なし。PSA保証4,500円・遊戯王表は未収録カテゴリのため見送り',
    '買取ひよこ X @kaitorihiyoko 12/06 14:45時点で当日の「本日の買取価格」は未投稿（最新は12/05 15:41の価格更新ポスト）→12/05値のまま据え置き',
    'トレカキャンプ 買取情報 X @Torecacamp_buy 12/06 14:45時点で未開封BOX表は未投稿（11:45頃のPSA10買取表と12/05夜のハドウシーカー単体表のみ）→BOX据え置き',
    'カードラボ名古屋大須店 X @osu_clabo・トレカマスター大須 X @TCG_Master_Osu・三洋堂トレカ館大須 X @sanyodoTCG_osu は12/06午前の販売・買取保証ポストのみで、当日のポケカBOX表の新規投稿なし（据え置き）',
]
d['meta']['sources'] = SRC + d['meta']['sources']

d['meta']['notices'] = [
    {'date': '2026-12-06', 'shop': '14:35枠（サムライ・番長・GIRAFULL・竜星の嵐）', 'game': 'pokeca', 'storeId': '',
     'title': '12/06午後：ハドウシーカーは番長6,300・サムライ6,600へ下落／ひよこ7,200が今日の最高値',
     'body': '14時台の買取表で、ハドウシーカーは買取番長が6,800→6,300（シュリ無6,200→5,500）、買取サムライが6,800→6,600（シュリ無6,200→6,000）と下げました。今日の最高はひよこの12/05値7,200のままです。サムライはアビスアイ6,500→6,400、151のシュリ無32,000→30,000（シュリ有35,000据え置き）。番長はストームエメラルダ6,800→6,600、アビスアイ6,500→6,300、インフェルノX13,000→12,800、メガブレイブ6,500→6,300、メガシンフォニア6,300→6,100、超電ブレイカー25,200→24,000、30thのシュリ無15,800→16,000。EXPOは14:46の再更新でメガドリームexが9,700→10,000へ上がりました。GIRAFULLはメガガブリアスZex SRが600→800、竜星の嵐は未反映だった12/5表でメガルカリオZex SARが8,000→10,000です。' },
    {'date': '2026-12-06', 'shop': '14:35枠（ワンピース）', 'game': 'onepiece', 'storeId': '',
     'title': '12/06午後ワンピ：番長OP-18 7,000→7,100（EXPOと同値）、OP-17 7,600・EB-05 7,600は据え置き',
     'body': '買取番長がOP-18を7,000→7,100へ上げ、EXPOの7,100と並びました（今日の最高はシンソク7,100・サムライ6,600・ひよこ6,400）。OP-17 7,600はEXPO・アムタフ7,000を上回り番長が最高、EB-05 7,600はひよこ8,500に次ぐ2番手です。買取サムライのワンピBOX表は全種据え置きでした。' },
    {'date': '2026-12-06', 'shop': 'BOX表 未投稿の店', 'game': 'pokeca', 'storeId': '',
     'title': '12/06午後：ひよこ・トレカキャンプ・カードラボ・トレマス・三洋堂は当日表の追加なし',
     'body': '買取ひよこは14:45時点で12/06の「本日の買取価格」が未投稿（最新は12/05 15:41版）、トレカキャンプはPSA10表のみ、カードラボ・トレカマスター・三洋堂は午前の販売情報のみでした。アムタフも12時オープン表以降のBOX追加はなく、いずれも据え置きです。' },
] + d['meta']['notices']

d['meta']['updatedAt'] = NOW

print('changes:', len(changes), 'added:', len(added))
for c in changes:
    print('  ', c)

if not DRY:
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written', P)
else:
    print('DRY RUN (use --apply)')
