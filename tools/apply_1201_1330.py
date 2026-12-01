#!/usr/bin/env python3
"""2026-12-01 13:30回の定期更新（買取ひよこ・シンソク・トレカキャンプ）を data.json に反映する。

出典（すべて原寸DL→目視照合、または公式サイトのテキスト価格）:
  買取ひよこ @kaitorihiyoko 12/01 13:09「本日の買取価格」画像4枚
    https://x.com/kaitorihiyoko/status/2127616003324665982
    （1枚目=ポケカBOX／2枚目=ポケカその他セット／3枚目=ワンピBOX・DB・その他／4枚目=その他商品）
    13:13のハドウシーカー単独更新（6,400／5,600／パック120）と一致
    https://x.com/kaitorihiyoko/status/2127617132116705343
  シンソク @shinsoku_price 12/01 12:44「ポケカ未開封BOX買取表」画像
    https://x.com/shinsoku_price/status/2127609752608031030
    公式サイト郵送買取一覧の同名BOX40件と価格が一致（https://shinsoku-tcg.com/yuso-kaitori・2026-12-01 13:42取得）
  シンソク 公式 ワンピ未開封BOX郵送買取価格一覧（https://shinsoku-tcg.com/yuso-kaitori/onepiece・13:45取得）
  トレカキャンプ @Torecacamp_buy 12/01 12:49/MUR・SR・SAR、12:53/AR、13:04/RR のテキスト投稿
    https://x.com/Torecacamp_buy/status/2127611076137332920
    https://x.com/Torecacamp_buy/status/2127611986028712056
    https://x.com/Torecacamp_buy/status/2127614901187453256
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
ASOF = '2026-12-01'

HIYOKO_URL = 'https://x.com/kaitorihiyoko/status/2127616003324665982'
SHINSOKU_URL = 'https://x.com/shinsoku_price/status/2127609752608031030'
SHINSOKU_HP_OP = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
TORECAMP_URL = 'https://x.com/Torecacamp_buy/status/2127611076137332920'

# ---- 買取ひよこ 12/01 ポケカBOX（シュリンク付き表＝有/無の順） ----
hiyoko_pokeca = [
    ('hadou', 'sealed', 6400), ('hadou', 'opened', 5600),
    ('30th', 'sealed', 14900), ('30th', 'opened', 14000),
    ('stormemerald', 'sealed', 5600),
    ('abysseye', 'sealed', 5800),
    ('ninjaspinner', 'sealed', 6500),
    ('munikis', 'sealed', 6700),
    ('megadream', 'sealed', 9500),
    ('infernox', 'sealed', 14000),
    ('megabrave', 'sealed', 6300),
    ('megasymphonia', 'sealed', 5700),
    ('blackbolt', 'sealed', 20000),
    ('whiteflare', 'sealed', 19500),
    ('rocket', 'sealed', 18500),
    ('heatwave', 'sealed', 16500),
    ('terastal', 'sealed', 14500),
    ('supervolt', 'sealed', 25000),
    ('paradise', 'sealed', 14000),
]
# ポケモンカード151 は「シュリンクなし」欄のみの掲載（BOX欄は 37,500 の1本）
hiyoko_151 = 37500

# ---- 買取ひよこ 12/01 ワンピBOX（BOX単一価格） ----
hiyoko_onepiece = {
    'op01': 30500, 'op05': 39000, 'op16': 6500, 'op17': 5500, 'op18': 6000,
    'eb01': 20000, 'eb02': 23000, 'eb03': 10300, 'eb04': 13000, 'eb05': 5500,
    'prb01': 18000, 'prb02': 9000,
}
# HEROINES PRECIOUS BOX は 12/01 の表で「-」（買取停止）
HIYOKO_STOPPED = ['heroinesprecious']

# ---- シンソク 12/01 ポケカBOX（店頭＝郵送 同価格・減額なし） ----
shinsoku_pokeca = {
    'hadou': 6000, '30th': 14800, 'megabrave': 6200, 'infernox': 13000,
    'terastal': 14800, 'f151': 38000, 'supervolt': 25500, 'paradise': 14800,
    'blackbolt': 20500, 'whiteflare': 19700, 'rocket': 19000, 'heatwave': 16800,
    'munikis': 6800, 'ninjaspinner': 6000, 'abysseye': 5800,
    'stormemerald': 5800, 'megasymphonia': 5800, 'megadream': 9000,
}
shinsoku_onepiece = {
    'op01': 29300, 'op05': 38100, 'op16': 7100, 'op17': 5500, 'op18': 5000,
    'eb01': 18200, 'eb02': 20100, 'eb03': 8600, 'eb04': 12300, 'eb05': 5000,
    'prb01': 17700, 'prb02': 8700,
}
shinsoku_heroines = 13000

# ---- トレカキャンプ 12/01 ハドウシーカー シングル（カードID -> 価格） ----
torecamp = {
    'mega-lucario-mur': 37000,
    'mega-lucario-sr': 1500,
    'mega-lucario-sar': 9000,
    'mega-absol-sr': 600,
    'mega-absol-sar': 3700,
    'mega-garchomp-sr': 600,
    'mega-garchomp-sar': 3700,
    'koruni-sr': 800,
    'koruni-sar': 2600,
    'maxi-sar': 2000,
    'symbola-sar': 1000,
    'telepath-energy-sr': 900,
    'blastoise-ar': 700,
    'ninetales-ar': 300,
    'riolu-ar': 300,
    'regigigas-ar': 150,
}

boxes = {b['id']: b for b in d['boxes']}
cards = {c['id']: c for c in d['cards']}
changes = []


def set_offer(item, storeId, cond, price, asof, url, note):
    """同じ店・同じ状態の買取行があればその場で書き換え、無ければ同じ店の行の直後に足す。"""
    offers = item['offers']
    before = [(o.get('cond'), o.get('price'), o.get('asOf')) for o in offers
              if o['storeId'] == storeId and o.get('type') == 'buy']
    row = {'storeId': storeId, 'type': 'buy'}
    if cond is not None:
        row['cond'] = cond
    row.update({'price': price, 'asOf': asof, 'source': 'actual', 'sourceUrl': url})
    if note:
        row['note'] = note
    hit = None
    for i, o in enumerate(offers):
        if o['storeId'] == storeId and o.get('type') == 'buy' and o.get('cond') == cond:
            hit = i
            break
    if hit is not None:
        offers[hit] = row
    else:
        pos = [i for i, o in enumerate(offers) if o['storeId'] == storeId]
        if pos:
            offers.insert(pos[-1] + 1, row)
        else:
            offers.append(row)
    after = [(o.get('cond'), o.get('price'), o.get('asOf')) for o in offers
             if o['storeId'] == storeId and o.get('type') == 'buy']
    if before != after:
        changes.append((item.get('name'), storeId, before, after))


# 1) 買取ひよこ ポケカBOX
for bid, cond, price in hiyoko_pokeca:
    set_offer(boxes[bid], 'hiyoko', cond, price, ASOF, HIYOKO_URL,
              '12/01 本日の買取価格（表はシュリンク付き/なしの2価格）')

f151 = boxes['f151']
f151['offers'] = [o for o in f151['offers'] if not (o['storeId'] == 'hiyoko' and o.get('type') == 'buy')]
set_offer(f151, 'hiyoko', 'opened', hiyoko_151, ASOF, HIYOKO_URL,
          '12/01 本日の買取価格（ポケカ151は「シュリンクなし」欄のみの掲載）')

# 2) 買取ひよこ ワンピBOX
for bid, price in hiyoko_onepiece.items():
    set_offer(boxes[bid], 'hiyoko', 'sealed', price, ASOF, HIYOKO_URL,
              '12/01 本日の買取価格（ワンピBOX単一価格）')

for bid in HIYOKO_STOPPED:
    b = boxes[bid]
    b['offers'] = [o for o in b['offers'] if not (o['storeId'] == 'hiyoko' and o.get('type') == 'buy')]
    changes.append((b.get('name'), 'hiyoko', 'stop', '-'))

# 3) シンソク ポケカBOX（既存の11/30深夜投稿を出典にしていた分も12/01の表へ差し替え）
for bid, price in shinsoku_pokeca.items():
    set_offer(boxes[bid], 'shinsoku', 'sealed', price, ASOF, SHINSOKU_URL,
              'シンソク 12/01 ポケカ未開封BOX買取表（無制限・減額なし／公式郵送買取一覧と同価格）')

# 4) シンソク ワンピBOX（12/01のX表は未投稿のため公式サイトの郵送買取価格一覧を出典にする）
for bid, price in shinsoku_onepiece.items():
    set_offer(boxes[bid], 'shinsoku', 'sealed', price, ASOF, SHINSOKU_HP_OP,
              'シンソク公式 ワンピ未開封BOX買取価格一覧（2026-12-01 13:45取得・減額なし）')
set_offer(boxes['heroinesprecious'], 'shinsoku', 'sealed', shinsoku_heroines, ASOF, SHINSOKU_HP_OP,
          'シンソク公式 郵送買取価格一覧（未開封・2026-12-01 13:45取得）')

# 5) トレカキャンプ 12/01 ハドウシーカー シングル
for cid, price in torecamp.items():
    c = cards[cid]
    set_offer(c, 'torecamp', None, price, ASOF, TORECAMP_URL,
              'トレカキャンプ 12/01 ハドウシーカー買取（MUR/SR/SAR・AR・RRの3投稿）')

# ---- 店舗メモ・確認日 ----
for s in d['stores']:
    if s['id'] == 'hiyoko':
        s['lastChecked'] = ASOF
        s['note'] = ('郵送買取専門（店頭なし・全国対応）。公式LINEで「予約」と商品名・数量・価格を送り、'
                     '予約番号の返信後に発送する方式。商品到着の翌日から3営業日以内に振込（平均1.2日実績）。'
                     'パック買取は各10パックから。12/01の表はポケカ58種（BOX＋パック）とワンピBOX26種を掲載し、'
                     'BOXはシュリンク有／無の2価格、または単一価格。古い弾は「シュリンクなし」欄のみの買取。'
                     '12/01はハドウシーカー6,400/5,600・30th 14,900/14,000などBOXが軒並み値下げ、'
                     'HEROINES PRECIOUS BOXは買取停止（表記 -）。')
    elif s['id'] == 'shinsoku':
        s['lastChecked'] = ASOF
        s['note'] = s['note'].replace('11/30のBOX表', '11/30・12/01のBOX表')
        if '12/01のポケカBOX表' not in s['note']:
            s['note'] += ('12/01のポケカBOX表は登録18種のうち11種が前日より値下げ（151 38,000／30th 14,800／'
                          'ハドウシーカー6,000）。公式サイトの郵送買取価格一覧と同価格。'
                          'ワンピBOXの12/01 X表は未投稿のため公式サイトの価格一覧を出典にしている。')
    elif s['id'] == 'torecamp':
        s['lastChecked'] = ASOF
    elif s['id'] == 'amtaf':
        s['note'] = ('買取専門・その場で全額現金。強化買取表をXで公開。月曜・火曜は定休（12/01は定休日で次回12/2(水)12:00〜）。')
    elif s['id'] == 'koduckya':
        s['note'] = s['note'].replace(
            'Xで「減額なしBOX買取表」とPSA10買取表を毎日更新。',
            'Xで「減額なしBOX買取表」とPSA10買取表を毎日更新（12/01はPSA10表のみでBOX表は未投稿）。')

# ---- meta ----
d['meta']['updatedAt'] = '2026-12-01T13:55:00+09:00'
d['meta']['disclaimer'] = (
    '個人用プロトタイプです。掲載価格は2026-11-27〜12-01に店舗X・各店サイト・集計サイト・お宝創庫グループPOSで'
    '確認した実データのみを収録しています（未確認店舗は空欄）。PSA10は鑑定品の買取価格で、ケース割れ・インクド・'
    '日焼け・旧ラベルなどで減額・返却になることがあります。売る前に必ず各店の最新買取表と店頭査定を確認してください。')

src = d['meta'].setdefault('sources', [])
for line in [
    '買取ひよこ X @kaitorihiyoko 12/01 13:09「本日の買取価格」画像4枚（ポケカBOX/その他セット/ワンピBOX・DB/その他商品。原寸DL→目視照合／'
    'https://x.com/kaitorihiyoko/status/2127616003324665982）と13:13のハドウシーカー更新（6,400/5,600/パック120・'
    'https://x.com/kaitorihiyoko/status/2127617132116705343）',
    'シンソク X @shinsoku_price 12/01 12:44 ポケカ未開封BOX買取表（画像を原寸DL→目視照合。公式サイト郵送買取一覧の同名BOX40件と価格一致／'
    'https://x.com/shinsoku_price/status/2127609752608031030）',
    'シンソク 公式 郵送買取価格一覧 ポケカBOX40件（2026-12-01 13:42取得・https://shinsoku-tcg.com/yuso-kaitori）',
    'シンソク 公式 郵送買取価格一覧 ワンピ未開封BOX（2026-12-01 13:45取得・https://shinsoku-tcg.com/yuso-kaitori/onepiece）',
    'トレカキャンプ X @Torecacamp_buy 12/01 12:49-13:04 ハドウシーカー買取（MUR/SR/SAR・AR・RRの3投稿／'
    'https://x.com/Torecacamp_buy/status/2127611076137332920）',
]:
    if line not in src:
        src.append(line)

notices = d['meta'].setdefault('notices', [])
notices.insert(0, {
    'date': ASOF,
    'shop': '買取ひよこ🐣',
    'storeId': 'hiyoko',
    'game': 'pokeca',
    'title': 'ひよこ 12/01 13:09更新：ポケカBOXがほぼ全種値下げ📉 151は¥37,500（シュリンクなしのみ）',
    'body': ('12/01の本日の買取価格表（画像4枚）を反映。ハドウシーカー 6,600/5,900→6,400/5,600（13:13の単独更新とも一致）、'
             '30th 15,200/14,300→14,900/14,000、151 39,800→37,500（表は「シュリンクなし」欄のみ＝シュリンク有は買取対象外）、'
             'ブラックボルト 21,000→20,000、ホワイトフレア 20,200→19,500、ロケット団の栄光 20,000→18,500、'
             '熱風のアリーナ 17,500→16,500、テラスタルフェス 15,500→14,500、超電ブレイカー 25,800→25,000、'
             '楽園ドラゴーナ 14,700→14,000、ニンジャスピナー 6,800→6,500、アビスアイ 6,300→5,800、ムニキスゼロ 7,000→6,700、'
             'メガブレイブ 6,600→6,300、メガシンフォニア 6,200→5,700、ストームエメラルダ 5,800→5,600、'
             'MEGAドリームex 10,000→9,500、インフェルノXは14,000で据え置き。'),
})
notices.insert(0, {
    'date': ASOF,
    'shop': '買取ひよこ🐣',
    'storeId': 'hiyoko',
    'game': 'onepiece',
    'title': 'ひよこ 12/01更新：ワンピBOXはEB-02 ¥23,000・OP-01 ¥30,500へ／HEROINES PRECIOUS BOXは買取停止',
    'body': ('EB-02 27,000→23,000（-4,000）、OP-01 32,000→30,500、OP-05 40,000→39,000、EB-04 14,300→13,000、'
             'EB-05 6,500→5,500、PRB-01 20,000→18,000、PRB-02 9,300→9,000、OP-16 7,400→6,500、OP-17 5,600→5,500は値下げ。'
             'EB-01 20,000・EB-03 10,300・OP-18 6,000は据え置き。HEROINES PRECIOUS BOXは12/01の表で「-」＝買取停止'
             '（11/30は13,200）なので、ひよこの価格は削除してシンソクの¥13,000に切り替えました。'),
})
notices.insert(0, {
    'date': ASOF,
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': 'シンソク 12/01 12:44更新：ポケカBOXを一斉値下げ（151 ¥38,000・30th ¥14,800）',
    'body': ('12/01のポケカ未開封BOX買取表（画像）を反映。11/30深夜に反映した表からさらに下がり、151 40,000→38,000、'
             'インフェルノX 13,500→13,000、超電ブレイカー 26,000→25,500、ブラックボルト 21,000→20,500、'
             'ホワイトフレア 20,000→19,700、テラスタルフェス 15,000→14,800、ニンジャスピナー 6,500→6,000、'
             'ムニキスゼロ 6,900→6,800、アビスアイ 6,000→5,800、メガシンフォニア 6,000→5,800、MEGAドリームex 9,500→9,000。'
             'ハドウシーカー6,000・30th 14,800・メガブレイブ6,200・楽園ドラゴーナ14,800・ロケット団19,000・熱風16,800・'
             'ストームエメラルダ5,800は据え置き。公式サイトの郵送買取価格一覧（40件）と同価格でした。'),
})
notices.insert(0, {
    'date': ASOF,
    'shop': 'トレカキャンプ 大須店',
    'storeId': 'torecamp',
    'game': 'pokeca',
    'title': 'トレカキャンプ 12/01昼の表：ハドウシーカー MUR ¥37,000／SAR メガルカリオZex ¥9,000へ',
    'body': ('12/01 12:49〜13:04の3投稿（MUR・SR・SAR／AR／RR）から登録済み16枚を更新。'
             'メガルカリオZexはMUR 35,000→37,000、SAR 8,500→9,000、SR 1,300→1,500。'
             'SARはメガアブソルZex 3,700、メガガブリアスZex 3,700、コルニの本気 2,600、マキシの熱血 2,000、シンボラーex 1,000、'
             'SRはコルニの本気 800、テレパス超エネルギー 900、ARはカメックス700・キュウコン300・リオル300・レジギガス150。'
             'BOX買取の投稿は12/01は出ていません。'),
})

P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
for row in changes:
    print(row)
print('changes', len(changes))
