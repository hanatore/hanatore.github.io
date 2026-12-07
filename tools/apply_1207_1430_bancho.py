#!/usr/bin/env python3
"""買取番長（@KaitoriBancho）2026-12-07 14:04〜14:09の買取表と、
AMTAF名古屋大須店（@AMTAF_SHOP_2）の12/06 PSA保証4,500円を data.json に反映する。

出典（すべて2026-12-07 14:04〜14:12 JST投稿・画像は ?name=large で原寸DL→1枚ずつ目視照合）:
  30th CELEBRATION  https://x.com/KaitoriBancho/status/2129805598095269918
  ポケカBOX表       https://x.com/KaitoriBancho/status/2129805513324171563 （画像3枚）
  30th関連商品      https://x.com/KaitoriBancho/status/2129805233853444165 （FUTURISTIC 42,000 ほか・BOX扱いなし）
  ワンピBOX表       https://x.com/KaitoriBancho/status/2129805154396602844 （画像3枚）
  OP-17/EB-05強化   https://x.com/KaitoriBancho/status/2129804936431145192
  ユニアリ表        https://x.com/KaitoriBancho/status/2129804876482035739 （未収録ゲーム）
  スペシャルBOX/パック https://x.com/KaitoriBancho/status/2129804261508964484 （未収録カテゴリ）

注意: @AMTAF_SHOP の「12/7 買取表更新」は大阪・日本橋店のシングル表で、名古屋大須店（@AMTAF_SHOP_2）の
      価格ではないため amtaf の BOX 価格には反映しない（店舗note とお知らせに明記）。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-07'
NOW = '2026-12-07T14:48:00+09:00'

U_30TH = 'https://x.com/KaitoriBancho/status/2129805598095269918'
U_PK = 'https://x.com/KaitoriBancho/status/2129805513324171563'
U_30GOODS = 'https://x.com/KaitoriBancho/status/2129805233853444165'
U_OP = 'https://x.com/KaitoriBancho/status/2129805154396602844'
U_OP17 = 'https://x.com/KaitoriBancho/status/2129804936431145192'
U_UNI = 'https://x.com/KaitoriBancho/status/2129804876482035739'
U_SP = 'https://x.com/KaitoriBancho/status/2129804261508964484'

PK_NOTE = '買取番長 X 12/07 14:09 ポケカBOX表（画像を原寸DL→絵柄・価格を目視照合）'
OP_NOTE = '買取番長 X 12/07 14:08 ワンピBOX表（画像を原寸DL→値段を目視照合）'

# box_id: (sealed, opened or None, url, note)
bancho = {
    # ポケカ（画像3枚のBOX表＋ハドウシーカー・30th単体ポスト）
    'hadou': (6300, 6000, U_PK, '買取番長 X 12/07 14:09 ハドウシーカー買取（シュリ無 5,500→6,000）'),
    '30th': (17200, 16000, U_30TH, '買取番長 X 12/07 14:09 30th CELEBRATION買取（17,000→17,200・規定数集まり次第終了）'),
    'stormemerald': (6600, 5800, U_PK, PK_NOTE),
    'abysseye': (6500, 5500, U_PK, PK_NOTE + '（シュリ有 6,300→6,500）'),
    'ninjaspinner': (6300, 5500, U_PK, PK_NOTE),
    'munikis': (6500, 6200, U_PK, PK_NOTE),
    'megadream': (9500, 8500, U_PK, PK_NOTE + '（シュリ有 9,000→9,500）'),
    'infernox': (13000, 9000, U_PK, PK_NOTE + '（シュリ有 12,800→13,000）'),
    'megabrave': (6500, None, U_PK, PK_NOTE + '・シュリンク無は買取不可（表で×）・6,300→6,500'),
    'megasymphonia': (6300, None, U_PK, PK_NOTE + '・シュリンク無は買取不可（表で×）・6,100→6,300'),
    'blackbolt': (20000, 15000, U_PK, PK_NOTE),
    'whiteflare': (19000, 14500, U_PK, PK_NOTE + '（シュリ有 19,500→19,000）'),
    'rocket': (19000, 14500, U_PK, PK_NOTE),
    'heatwave': (16000, 12000, U_PK, PK_NOTE),
    'terastal': (14000, 11500, U_PK, PK_NOTE),
    'supervolt': (24000, 16000, U_PK, PK_NOTE),
    'paradise': (14500, 10000, U_PK, PK_NOTE),
    # ワンピース（テープ付きBOX／カートン）
    'op18': (7100, None, U_OP, '買取番長 X 12/07 14:08 OP-18 神の支配（据え置き・カートン85,200・テープカット品不可）'),
    'op17': (7600, None, U_OP17, '買取番長 X 12/07 14:07 OP-17超強化買取（据え置き・カートン93,000）'),
    'eb05': (7600, None, U_OP17, '買取番長 X 12/07 14:07 EB-05超強化買取（据え置き・カートン93,000）'),
    'op16': (7500, None, U_OP, OP_NOTE + '（カートン92,000）'),
    'eb01': (18000, None, U_OP, OP_NOTE + '（カートン216,000）'),
    'eb02': (20000, None, U_OP, OP_NOTE + '（カートン240,000）'),
    'eb03': (10500, None, U_OP, OP_NOTE + '（カートン128,000）'),
    'eb04': (12500, None, U_OP, OP_NOTE + '（カートン152,000）'),
    'prb01': (17600, None, U_OP, OP_NOTE + '（17,500→17,600・カートン176,000）'),
    'prb02': (9000, None, U_OP, OP_NOTE + '（カートン180,000）'),
    'op01': (30000, None, U_OP, OP_NOTE + '（カートン365,000）'),
    'op05': (35000, None, U_OP, OP_NOTE + '（カートン420,000）'),
}

boxes = {b['id']: b for b in d['boxes']}
changes = []
for box_id, (sealed, opened, url, note) in bancho.items():
    b = boxes.get(box_id)
    if not b:
        print('missing box', box_id)
        continue
    offers = [o for o in b.get('offers', []) if not (o['storeId'] == 'bancho' and o.get('type') == 'buy')]
    kept_pokeca = b.get('offers', [])
    sealed_new = {'storeId': 'bancho', 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                  'asOf': TODAY, 'source': 'actual', 'sourceUrl': url, 'note': note}
    if opened is not None:
        offers.append({'storeId': 'bancho', 'type': 'buy', 'cond': 'opened', 'price': opened,
                       'asOf': TODAY, 'source': 'actual', 'sourceUrl': url, 'note': note})
    offers.append(sealed_new)
    # 変更点の記録（旧値比較）
    for old in kept_pokeca:
        if old['storeId'] == 'bancho' and old.get('type') == 'buy':
            cond = old.get('cond') or 'sealed'
            new_price = sealed if cond == 'sealed' else opened
            if new_price is not None and old.get('price') != new_price:
                changes.append((b['name'], cond, old.get('price'), new_price))
    b['offers'] = offers

for s in d['stores']:
    if s['id'] == 'bancho':
        s['lastChecked'] = TODAY
        s['note'] = ('持ち込みのみ・現金買取（振込希望は当日入金対応）。BOX買取価格をXで日次更新、規定数で価格変更。'
                     '店舗前に駐車場2台。再シュリンク品は通報対象。営業14:30〜20:30。'
                     '12/07 14:04〜14:09の表：ハドウシーカー6,300／シュリ無6,000、30th CELEBRATION 17,200／16,000、'
                     'ストームエメラルダ6,600／5,800、アビスアイ6,500／5,500、ニンジャスピナー6,300／5,500、'
                     'ムニキスゼロ6,500／6,200、メガドリームex9,500／8,500、インフェルノX13,000／9,000、'
                     'メガブレイブ6,500（シュリ無なし）、メガシンフォニア6,300（シュリ無なし）、超電ブレイカー24,000／16,000、'
                     'ブラックボルト20,000／15,000、ホワイトフレア19,000／14,500、熱風のアリーナ16,000／12,000、'
                     'ロケット団の栄光19,000／14,500、テラスタルフェスex14,000／11,500、楽園ドラゴーナ14,500／10,000。'
                     '151 BOXは表になし。ワンピはOP-18 7,100・OP-17 7,600・EB-05 7,600・PRB-01 17,600ほか（テープカット品不可）。'
                     '30th関連はFUTURISTIC BOX 42,000・エーフィ&ブラッキー プレミアムデッキセット10,000・9種セット10,500。'
                     'PSA10（AR/CHR）¥4,000保証／PSA9 ¥2,000保証（同一カードお一人5枚まで・状態により減額）。')
    if s['id'] == 'amtaf':
        s['lastChecked'] = TODAY
        s['note'] = ('買取専門・その場で全額現金。強化買取表をXで公開。月曜・火曜は定休（12/07は定休日）。'
                     '次回営業は12/09(水)15:00〜19:30（システムメンテナンスのため15時開店）。'
                     'PSA保証は12/06からPSA10 4,500円／PSA9 2,000円に増額（在庫状況・相場で変動）。'
                     'BOX表は12/06 12時オープン表の価格（ハドウシーカー6,300／5,500・30th16,500／14,500ほか）のまま。'
                     'なお@AMTAF_SHOPは大阪・日本橋店のアカウントで、12/07の「買取表更新」はシングル買取表のため名古屋には未反映。')

# PSA保証（アムタフ名古屋大須 PSA10 4,000→4,500）
for g in d['guarantees']:
    if g.get('storeId') == 'amtaf' and g.get('label', '').startswith('PSA10'):
        g['amount'] = 4500
        g['asOf'] = '2026-12-06'
        g['source'] = 'actual'
        g['sourceUrl'] = 'https://x.com/AMTAF_SHOP_2/status/2129409409382326608'
        g['note'] = 'AMTAF名古屋大須店 X 12/06「PSA保証緊急募集・金額UP 4,500円買取」（PSA9は2,000円）'
        g['conditions'] = ['PSA10が対象（PSA9は2,000円）',
                           '12/06から4,000円→4,500円に増額（緊急募集）',
                           '在庫状況・相場で予告なく変更・終了の場合あり',
                           '名古屋大須店・天白店の店頭、または郵送で受付']

# 出典
srcs = [s for s in d['meta']['sources'] if not s.startswith('買取番長 X @KaitoriBancho 12/06')]
new_srcs = [
    ('買取番長 X @KaitoriBancho 12/07 14:04〜14:09の各買取表（画像を原寸DL→絵柄・価格を目視照合：'
     'ハドウシーカー6,300／シュリ無5,500→6,000、30th 17,000→17,200／16,000、アビスアイ6,300→6,500／5,500、'
     'メガドリームex9,000→9,500／8,500、インフェルノX12,800→13,000／9,000、メガブレイブ6,300→6,500（シュリ無×）、'
     'メガシンフォニア6,100→6,300（シュリ無×）、ホワイトフレア19,500→19,000／14,500、'
     'ストームエメラルダ6,600／5,800・ニンジャスピナー6,300／5,500・ムニキスゼロ6,500／6,200・ブラックボルト20,000／15,000・'
     '熱風16,000／12,000・ロケット団19,000／14,500・テラスタル14,000／11,500・超電ブレイカー24,000／16,000・楽園ドラゴーナ14,500／10,000は据え置き／'
     f'{U_PK} ・{U_30TH}）。ワンピBOX表はOP-18 7,100（カートン85,200）・OP-17 7,600・EB-05 7,600・OP-16 7,500・'
     'EB-01 18,000・EB-02 20,000・EB-03 10,500・EB-04 12,500・PRB-01 17,500→17,600・PRB-02 9,000・OP-01 30,000・OP-05 35,000'
     f'（{U_OP} ・{U_OP17}）。30th関連はFUTURISTIC BOX 42,000・エーフィ&ブラッキー10,000・9種セット10,500（{U_30GOODS}）、'
     'ユニアリ表とスペシャルBOX・バラパック表は未収録カテゴリのため見送り'
     f'（{U_UNI} ・{U_SP}）'),
    ('AMTAF名古屋大須 X @AMTAF_SHOP_2 12/07 固定ポスト「月曜・火曜は定休日／次回営業日は12/9(水)15:00〜19:30（システムメンテナンス）」'
     '（https://x.com/AMTAF_SHOP_2/status/2129583374914498788）と12/06「PSA保証緊急募集 4,500円買取」'
     '（https://x.com/AMTAF_SHOP_2/status/2129409409382326608）。@AMTAF_SHOP（大阪・日本橋店）12/07 14:12の'
     '「12/7 買取表更新」はシングル買取表（カビゴンex 270,000・カイオーガex 130,000・ルギア 120,000ほか）のため名古屋大須店には未反映'
     '（https://x.com/AMTAF_SHOP/status/2129806334522798454）'),
]
d['meta']['sources'] = new_srcs + srcs

# お知らせ（app.js が読むのは meta.notices）
BANCHO_PK = {
    'id': 'notice-1207-1448-bancho-pk',
    'date': '12/07 14:48',
    'shop': '買取番長',
    'storeId': 'bancho',
    'game': 'pokeca',
    'title': '買取番長 12/07昼の表：ハドウシーカー シュリ無6,000・メガドリームex 9,500へ',
    'body': ('14:04〜14:09の各買取表（画像3枚を原寸DL→絵柄・価格を目視照合）を反映しました。'
             '値上げ＝ハドウシーカー シュリンク無し 5,500→6,000円、30th CELEBRATION 17,000→17,200円、'
             'アビスアイ 6,300→6,500円、メガドリームex 9,000→9,500円、インフェルノX 12,800→13,000円、'
             'メガブレイブ 6,300→6,500円、メガシンフォニア 6,100→6,300円。値下げ＝ホワイトフレア 19,500→19,000円。'
             'ハドウシーカー シュリ有6,300・ストームエメラルダ6,600／5,800・ニンジャスピナー6,300／5,500・'
             'ムニキスゼロ6,500／6,200・ブラックボルト20,000／15,000・熱風16,000／12,000・ロケット団19,000／14,500・'
             'テラスタル14,000／11,500・超電ブレイカー24,000／16,000・楽園ドラゴーナ14,500／10,000は据え置き、151は掲載なし。'
             '30thは規定数集まり次第終了。営業14:30〜20:30。'),
}
BANCHO_OP = {
    'id': 'notice-1207-1448-bancho-op',
    'date': '12/07 14:48',
    'shop': '買取番長',
    'storeId': 'bancho',
    'game': 'onepiece',
    'title': '買取番長 12/07：PRB-01 THE BESTが17,500→17,600円、OP-18は7,100円で据え置き',
    'body': ('テープ付きBOX：PRB-01 THE BEST 17,600円（+100）、OP-18 神の支配 7,100円（カートン85,200）、'
             'OP-17 世界最強の戦士 7,600（超強化買取も同額）、EB-05 7,600、OP-16 決戦の刻 7,500、'
             'EB-01 メモリアルコレクション 18,000、EB-02 Anime 25th 20,000、EB-03 Heroines Edition 10,500、'
             'EB-04 EGGHEAD CRISIS 12,500、PRB-02 9,000、OP-01 ロマンスドーン 30,000、OP-05 新時代の主役 35,000は据え置き。'
             'テープカット品・再テープ品は買取不可です。'),
}
AMTAF_N = {
    'id': 'notice-1207-1448-amtaf',
    'date': '12/07 14:48',
    'shop': 'アムタフ名古屋大須',
    'storeId': 'amtaf',
    'game': 'pokeca',
    'title': 'アムタフ名古屋大須は本日定休、次回12/9(水)15:00開店。PSA10保証は4,500円に',
    'body': ('月曜・火曜は定休日のため、本日の名古屋大須店のBOX買取表はありません（12/06 12時オープン表の価格のまま）。'
             '次回営業は12/9(水)、システムメンテナンスのため15:00〜19:30の開店です。'
             '12/06にPSA保証がPSA10 4,000→4,500円の緊急募集になっていたので保証額を更新しました（PSA9は2,000円）。'
             'なお本日14:12のアムタフ公式（@AMTAF_SHOP）の「12/7 買取表更新」は大阪・日本橋店のシングル表なので、'
             '名古屋大須店の価格としては反映していません。'),
}

def mirror(notice):
    """12/07午前の既存お知らせ（meta.notices に入っていないもの）をUI用の形式へ"""
    return {
        'id': notice.get('id'),
        'date': notice['date'],
        'shop': notice.get('store', ''),
        'storeId': notice.get('storeId', ''),
        'game': '',
        'title': notice['title'],
        'body': notice['body'],
    }

meta_notices = d['meta'].setdefault('notices', [])
have = {(n.get('id') or n.get('title')) for n in meta_notices}
adds = [BANCHO_PK, BANCHO_OP, AMTAF_N]
for n in d['notices']:
    if n.get('date', '').startswith('12/07') and (n.get('id') or n.get('title')) not in have:
        adds.append(mirror(n))
for n in reversed(adds):
    if (n.get('id') or n.get('title')) not in have:
        meta_notices.insert(0, n)

# 旧トップレベル notices も同じ内容で先頭に追加（記録用）
top_have = {(n.get('id') or n.get('title')) for n in d['notices']}
for n in reversed([BANCHO_PK, BANCHO_OP, AMTAF_N]):
    if (n.get('id') or n.get('title')) not in top_have:
        d['notices'].insert(0, n)

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('changed prices:', len(changes))
for c in changes:
    print('  ', c)
print('meta.notices:', len(meta_notices), 'first:', meta_notices[0]['title'][:40])
