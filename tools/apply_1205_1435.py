#!/usr/bin/env python3
# ハナトレ 2026-12-05 14:35枠
# 14時以降更新組：買取サムライ（14:00）・買取番長（14:03〜14:07）・GIRAFULL（14:29）
# 未投稿：竜星の嵐（ポケカ表なし）・トレマス（BOX表なし）・トレカキャンプ（BOX表なし）・カードラボ（投稿なし）
# 使い方: python3 tools/apply_1205_1435.py [--apply]
import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-05'
DRY = '--apply' not in sys.argv
changes = []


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


def set_offer(container, storeId, price, asOf, note, url, cond='sealed', add=False):
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), storeId, cond, o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            if url:
                o['sourceUrl'] = url
            if note is not None:
                o['note'] = note
            return True
    if add:
        container['offers'].append({'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
                                    'asOf': asOf, 'source': 'actual', 'sourceUrl': url, 'note': note})
        changes.append((container.get('name') or container.get('id'), storeId, cond + '(new)', None, price))
        return True
    raise KeyError((container.get('id'), storeId, cond))


# ============ 買取サムライ 12/05 14:00 ポケモン①（4枚）============
SU = 'https://x.com/kaitori_samurai/status/2129078331484303636'
SN = '買取サムライ 12/05 14:00投稿のBOX買取表（ポケモン①・X画像4枚を原寸DL→目視照合／持ち込み14-19時・規定数で締切）'
sam = {
    'hadou': (6800, 6200), '30th': (17200, 15000), 'stormemerald': (6800, 5500),
    'abysseye': (6500, 5600), 'ninjaspinner': (6300, 5800), 'munikis': (6300, 5800),
    'megadream': (10000, 8500), 'infernox': (12800, 10000), 'megabrave': (6300, 5400),
    'megasymphonia': (6300, 5400), 'blackbolt': (19000, 16000), 'whiteflare': (18000, 15500),
    'rocket': (17500, None), 'heatwave': (16000, 12000), 'terastal': (14000, 13000),
    'f151': (35000, 32000), 'supervolt': (22000, 15000), 'paradise': (14500, None),
}
for k, (s, o) in sam.items():
    set_offer(box(k), 'samurai', s, TODAY, SN, SU, 'sealed')
    if o is not None:
        set_offer(box(k), 'samurai', o, TODAY, SN, SU, 'opened')

# サムライ ワンピBOX表（12/05 14:00・画像3枚目）※全種据え置きを確認
SUO = 'https://x.com/kaitori_samurai/status/2129078331484303636'
SON = '買取サムライ 12/05 14:00投稿のワンピBOX買取表（X画像を原寸DL→目視照合・全種前回据え置き）'
sam_op = {'op18': 6600, 'eb05': 7000, 'op17': 7000, 'op16': 7300, 'op01': 25000,
          'op05': 32000, 'eb01': 17000, 'eb02': 19000, 'eb03': 10000, 'eb04': 13000,
          'prb01': 17000, 'prb02': 9000}
for k, v in sam_op.items():
    set_offer(box(k), 'samurai', v, TODAY, SON, SUO, 'sealed', add=True)

# ============ 買取番長 12/05 14:03〜14:07 ============
BU = 'https://x.com/KaitoriBancho/status/2129080142840619038'
BN = '買取番長 12/05 14:03のポケカ買取表（シュリ有=上段／無=下段・X画像3枚を原寸DL→目視照合）'
ban = {
    'hadou': (6800, 6200), 'abysseye': (6500, 5500), 'ninjaspinner': (6300, 5500),
    'munikis': (6500, 6200), 'infernox': (13000, 9000), 'megabrave': (6500, None),
    'megasymphonia': (6300, None), 'stormemerald': (6800, 5800), 'megadream': (9000, 8500),
    'blackbolt': (20000, 15000), 'whiteflare': (19500, 14500), 'heatwave': (16000, 12000),
    'rocket': (19000, 14500), 'terastal': (14000, 11500), 'supervolt': (25200, 16000),
    'paradise': (14500, 10000),
}
for k, (s, o) in ban.items():
    set_offer(box(k), 'bancho', s, TODAY, BN, BU, 'sealed')
    if o is not None:
        set_offer(box(k), 'bancho', o, TODAY, BN, BU, 'opened')

B30 = 'https://x.com/KaitoriBancho/status/2129080017888117038'
B30N = '買取番長 12/05 14:04の30th CELEBRATION買取（シュリ有17,000／無15,800・X画像を原寸DL→目視照合）'
set_offer(box('30th'), 'bancho', 17000, TODAY, B30N, B30, 'sealed')
set_offer(box('30th'), 'bancho', 15800, TODAY, B30N, B30, 'opened')

BOP = 'https://x.com/KaitoriBancho/status/2129079847674950037'
BOPN = '買取番長 12/05 14:03のワンピBOX買取表（BOXテープ付き／カートン併記・X画像3枚を原寸DL→目視照合）'
ban_op = {'op18': 7000, 'op01': 30000, 'op05': 35000, 'op16': 7500, 'eb01': 18000,
          'eb02': 20000, 'eb03': 10500, 'eb04': 12500, 'eb05': 7600,
          'prb01': 17500, 'prb02': 9000}
for k, v in ban_op.items():
    set_offer(box(k), 'bancho', v, TODAY, BOPN, BOP, 'sealed', add=True)

B17 = 'https://x.com/KaitoriBancho/status/2129079734822998340'
B17N = '買取番長 12/05 14:05のOP-17・EB-05単品買取（X画像2枚を原寸DL→目視照合）'
set_offer(box('op17'), 'bancho', 7600, TODAY, B17N, B17, 'sealed')
set_offer(box('eb05'), 'bancho', 7600, TODAY, B17N, B17, 'sealed')

# ============ GIRAFULL 大須 12/05 14:29 M7ハドウシーカー WANTED（3枚）============
GU = 'https://x.com/GIRAFULL_nagoya/status/2129085844636291583'
GN = 'GIRAFULL名古屋大須 12/05 14:29のポケカ買取表WANTED（X画像3枚を原寸DL→絵柄・レアリティ・型番・価格を目視照合）'
gir = {
    'mega-lucario-mur': 40000, 'mega-lucario-sar': 12000, 'mega-lucario-sr': 2000,
    'm7-lucario-rr': 600, 'mega-absol-sar': 4500, 'mega-garchomp-sar': 4300,
    'koruni-sar': 2800, 'maxi-sar': 1800, 'symbola-sar': 700,
    'mega-absol-sr': 800, 'koruni-sr': 800, 'mega-garchomp-sr': 600,
    'telepath-energy-sr': 700, 'blastoise-ar': 800, 'ninetales-ar': 200,
    'riolu-ar': 200, 'regigigas-ar': 200,
}
for cid, v in gir.items():
    set_offer(card(cid), 'girafull', v, TODAY, GN, GU, 'sealed')

print('changes:', len(changes))
for c in changes:
    print('  ', c)

if not DRY:
    d['meta']['updatedAt'] = '2026-12-05T14:50:00+09:00'
    d['meta']['sources'] = d['meta']['sources'] + [
        '買取サムライ X @kaitori_samurai 12/05 14:00「12/5本日の買取価格です」（X画像4枚を原寸DL→絵柄・価格を目視照合：ハドウシーカー6,800／6,200・30th CELEBRATION 17,200／15,000・ストームエメラルダ6,800／5,500・アビスアイ6,500／5,600・ニンジャスピナー6,300／5,800・ムニキスゼロ6,300／5,800・メガドリームex10,000／8,500・インフェルノX12,800／10,000・メガブレイブ6,300／5,400・メガシンフォニア6,300／5,400・ブラックボルト19,000／16,000・ホワイトフレア18,000／15,500・ロケット団17,500・熱風のアリーナ16,000／12,000・テラスタルフェスex14,000／13,000・151 35,000／32,000・超電ブレイカー22,000／15,000・楽園ドラゴーナ14,500／ワンピはOP-18 6,600・EB-05 7,000・OP-17 7,000・OP-16 7,300・OP-01 25,000・OP-05 32,000・EB-01 17,000・EB-02 19,000・EB-03 10,000・EB-04 13,000・PRB-01 17,000・PRB-02 9,000で全種据え置き／https://x.com/kaitori_samurai/status/2129078331484303636）',
        '買取番長 X @KaitoriBancho 12/05 14:03〜14:07の各買取表（X画像を原寸DL→絵柄・価格を目視照合：ハドウシーカー6,800／6,200・30th 17,000／15,800・アビスアイ6,500／5,500・ニンジャスピナー6,300／5,500・ムニキスゼロ6,500／6,200・インフェルノX13,000／9,000・メガブレイブ6,500・メガシンフォニア6,300・ストームエメラルダ6,800／5,800・メガドリームex9,000／8,500・ブラックボルト20,000／15,000・ホワイトフレア19,500／14,500・熱風のアリーナ16,000／12,000・ロケット団19,000／14,500・テラスタルフェスex14,000／11,500・超電ブレイカー25,200／16,000・楽園ドラゴーナ14,500／10,000・ワンピはOP-18 7,000・OP-17 7,600・OP-16 7,500・EB-01 18,000・EB-02 20,000・EB-03 10,500・EB-04 12,500・EB-05 7,600・OP-01 30,000・OP-05 35,000・PRB-01 17,500・PRB-02 9,000／https://x.com/KaitoriBancho/status/2129080142840619038 ・https://x.com/KaitoriBancho/status/2129080017888117038 ・https://x.com/KaitoriBancho/status/2129079847674950037 ・https://x.com/KaitoriBancho/status/2129079734822998340）',
        'GIRAFULL名古屋大須 X @GIRAFULL_nagoya 12/05 14:29「ポケカ 買取表更新」（X画像3枚を原寸DL→型番・レアリティを目視照合：メガルカリオZex MUR 40,000・SAR 12,000・SR 2,000・RR 600、メガアブソルZex SAR 4,500／SR 800、メガガブリアスZex SAR 4,300／SR 600、コルニの本気SAR 2,800／SR 800、マキシの熱血SAR 1,800／SR 300、シンボラーex SAR 700、テレパス超エネルギーSR 700、カメックスAR 800、キュウコンAR 200、リオルAR 200、レジギガスAR 200／https://x.com/GIRAFULL_nagoya/status/2129085844636291583）',
        '竜星の嵐 名古屋店 X @card_arashi_n 12/05 14:40時点でポケカ買取表は未投稿（ヴァンガード12/05更新表・ホロカ・商品入荷のみ）',
        'トレカマスター大須 X @TCG_Master_Osu 12/05 14:40時点でBOX表の追加なし（10:04のM7ハドウシーカーWANTEDを既反映、12:23のポケカ85種は「12/4更新版」のため据え置き）',
        'トレカキャンプ X @Torecacamp_buy 12/05 14:00の買取情報はXYシリーズR単体（BOX表は未投稿）',
        'カードラボ名古屋大須店 X @osu_clabo 12/05 14:40時点で当日の投稿なし（買取表未投稿）',
    ]
    notices = d.setdefault('notices', [])
    notices[0:0] = [
        {'date': '2026-12-05', 'shop': '14:35枠（買取サムライ・買取番長・GIRAFULL）', 'game': 'pokeca', 'storeId': '',
         'title': '12/05午後：ハドウシーカーはひよこ7,200が最高値のまま、サムライ・番長が6,800へ／30thはEXPO17,500が最高',
         'body': '14時以降更新の3店を反映しました。ハドウシーカーはサムライ7,100→6,800（シュリ無6,300→6,200）、番長も7,100→6,800（シュリ無6,500→6,200）で、ひよこ7,200が最高値のままです。30th CELEBRATIONはサムライ17,000→17,200（シュリ無15,000据え置き）、番長17,000／15,800据え置きで、EXPO17,500が最高値。番長はアビスアイ6,300→6,500、メガブレイブ6,200→6,500、メガシンフォニア6,000→6,300へ上げた一方、熱風のアリーナ17,000→16,000、ブラックボルト20,000／ホワイトフレア19,500は据え置き。サムライはブラックボルト20,000→19,000、ホワイトフレア19,000→18,000、ロケット団18,000→17,500、熱風16,200→16,000とMEGA旧弾を微下げ、メガドリームex9,800→10,000、メガブレイブ・メガシンフォニア6,200→6,300は上げました。GIRAFULL大須はM7ハドウシーカーのWANTEDを更新し、メガルカリオZex SAR 11,000→12,000、コルニの本気SAR 2,000→2,800、メガアブソルZex SAR 4,000→4,500、メガガブリアスZex SAR 4,300・SR 2,000・RR 600・カメックスAR 800へ。MUR40,000は最高値で据え置きです。竜星の嵐・トレマス・トレカキャンプ・カードラボはポケカBOX/当日買取表が未投稿のため据え置きです。'},
        {'date': '2026-12-05', 'shop': '14:35枠（ワンピース）', 'game': 'onepiece', 'storeId': '',
         'title': '12/05午後ワンピ：番長がOP-18 6,600→7,000、OP-17 7,600、OP-16 7,500、EB-01 18,000へ',
         'body': '買取番長のワンピ表を反映し、OP-18 6,600→7,000、OP-17 7,500→7,600、OP-16 8,000→7,500、EB-01 17,000→18,000、EB-03 10,200→10,500、EB-04 12,000→12,500が動きました。OP-01 30,000・OP-05 35,000・EB-02 20,000・EB-05 7,600・PRB-01 17,500・PRB-02 9,000は据え置き。サムライのワンピ表は全種前回同値でした。'},
    ]
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written')
