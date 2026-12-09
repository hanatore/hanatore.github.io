# -*- coding: utf-8 -*-
"""2026-12-07 14:40枠: シンソク（郵送）とおたちゅう。秋葉原5号店の実ページを再取得して反映。

取得（14:43 JST・curl 実HTML）:
  シンソク ポケカBOX   https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （192件を全件）
  シンソク ワンピBOX   https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （25件を全件）
  シンソク HEROINES PRECIOUS BOX は種別 UNOPENED_OTHER → 検索で12,500円を再確認
  おたちゅう ポケカBOX https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/ （142行）
  おたちゅう ワンピBOX https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/ （26行）

シンソクは HTML 埋め込みJSONの postal_purchase_price_s（状態S）とブラウザ表示の¥表記を照合。
おたちゅうは12/06の保存HTMLと行単位で突き合わせ、ポケカは価格変動ゼロ（表組み変更による監視の誤検知）、
ワンピは EB-05 / EB-03 / OP-16 の3件が下がっていたため反映する。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-07'
SLOT = '12/07 14:50'
NOW = '2026-12-07T14:50:00+09:00'

# ---- シンソク: box_id -> 状態S価格 ----
shinsoku = {
    'hadou': 6700, '30th': 17500, 'stormemerald': 6800, 'abysseye': 6100,
    'ninjaspinner': 6000, 'munikis': 6500, 'megadream': 10500, 'infernox': 13000,
    'megabrave': 6400, 'megasymphonia': 6000, 'blackbolt': 20000, 'whiteflare': 18500,
    'rocket': 18500, 'heatwave': 16000, 'terastal': 14600, 'supervolt': 23600,
    'paradise': 14000, 'f151': 39000,
    'op18': 6000, 'eb05': 7000, 'heroinesprecious': 12500, 'op17': 7000,
    'op16': 7000, 'eb04': 11000, 'eb03': 10600, 'prb02': 8600, 'eb02': 20100,
    'prb01': 18000, 'eb01': 17800, 'op05': 38100, 'op01': 28600,
}

# ---- おたちゅう: box_id -> (sealed, opened or None) ----
otachu_pk = {
    'hadou': (5500, 4500), '30th': (14000, 12000), 'stormemerald': (5500, 4500),
    'abysseye': (5500, 4000), 'ninjaspinner': (5500, 4500), 'munikis': (5000, 4500),
    'megadream': (9000, 6000), 'infernox': (12000, 8500), 'megabrave': (5500, 4000),
    'megasymphonia': (5500, 4000), 'blackbolt': (15000, 10000), 'whiteflare': (14000, 8000),
    'rocket': (16000, 9000), 'heatwave': (13000, 7500), 'terastal': (12000, 9000),
    'supervolt': (20000, 12000), 'paradise': (11000, 5500), 'f151': (30000, 25000),
}
otachu_op = {
    'op18': 6000, 'eb05': 6000, 'op17': 6000, 'op16': 6500, 'eb04': 11000,
    'eb03': 8500, 'prb02': 8000, 'eb02': 22000, 'prb01': 16000, 'eb01': 13000,
    'op05': 35000, 'op01': 27000,
}

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK_PK = f'シンソク 12/07 14:43 郵送買取価格一覧 ポケカBOX（状態S・減額なし／BOX192種全件再取得・実ページ照合）'
NOTE_SK_OP = f'シンソク 12/07 14:43 郵送買取価格一覧 ワンピBOX（状態S・減額なし／BOX25種全件再取得・実ページ照合）'
NOTE_SK_OP_OTHER = f'シンソク 12/07 14:43 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／実ページ照合）'
U_OT = 'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
U_OT_OP = 'https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/'
NOTE_OT_PK = 'おたちゅう。ポケカBOX買取表（12/06更新・全142行／12/07 14:43再取得・価格変動なし）'
NOTE_OT_OP = 'おたちゅう。ワンピBOX買取表（12/05更新・行12/02／12/07 14:43再取得）'

changes = []
touched_sk, touched_ot_pk, touched_ot_op = set(), set(), set()

for b in d['boxes']:
    bid = b['id']
    for o in b['offers']:
        sid = o.get('storeId')
        if sid == 'shinsoku':
            if bid not in shinsoku:
                raise SystemExit(f'unmapped shinsoku box: {bid}')
            new = shinsoku[bid]
            if o['price'] != new:
                changes.append(('シンソク', b['name'], o.get('cond'), o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY
            o['sourceUrl'] = U_SK
            o['note'] = (NOTE_SK_OP_OTHER if bid == 'heroinesprecious'
                         else NOTE_SK_PK if b['game'] == 'pokeca' else NOTE_SK_OP)
            touched_sk.add(bid)
        elif sid == 'otachu':
            if b['game'] == 'pokeca':
                if bid not in otachu_pk:
                    raise SystemExit(f'unmapped otachu pk box: {bid}')
                new = otachu_pk[bid][0 if o.get('cond') == 'sealed' else 1]
                o['sourceUrl'] = U_OT
                o['note'] = NOTE_OT_PK
                touched_ot_pk.add(bid)
            else:
                if bid not in otachu_op:
                    raise SystemExit(f'unmapped otachu op box: {bid}')
                new = otachu_op[bid]
                o['sourceUrl'] = U_OT_OP
                o['note'] = NOTE_OT_OP
                touched_ot_op.add(bid)
            if o['price'] != new:
                changes.append(('おたちゅう', b['name'], o.get('cond'), o['price'], new))
            o['price'] = new
            o['asOf'] = TODAY

for name, want, got in (('shinsoku', set(shinsoku), touched_sk),
                        ('otachu_pk', set(otachu_pk), touched_ot_pk),
                        ('otachu_op', set(otachu_op), touched_ot_op)):
    if want - got:
        raise SystemExit(f'{name}: boxes without offer: {sorted(want - got)}')

# 店舗メタ
for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
    elif s['id'] == 'otachu':
        s['lastChecked'] = TODAY
        s['note'] = ('宅配買取（秋葉原5号店）。ポケカBOX表は12/06更新で全142行（シュリンク有無別）、'
                     '12/07 14:43に全行再取得して価格変動なしを確認。ワンピBOX表は12/05更新（行12/02）で'
                     'EB-05 6,000・EB-03 8,500・OP-16 6,500へ。')

# お知らせ
SK_N = {
    'id': 'notice-1207-1450-shinsoku',
    'date': SLOT,
    'shop': 'シンソク（郵送）',
    'storeId': 'shinsoku',
    'game': '',
    'title': 'シンソク 12/07午後：アビスアイ6,100・メガブレイブ6,400へ、ロケット団は18,500に',
    'body': ('ポケカBOX192種・ワンピBOX25種を全件再取得し、7件の値動きを反映しました。'
             '値上げ＝アビスアイ 6,000→6,100円、ニンジャスピナー 5,800→6,000円、'
             'ムニキスゼロ 6,400→6,500円、メガブレイブ 6,000→6,400円、メガシンフォニア 5,800→6,000円。'
             '値下げ＝ロケット団の栄光 19,000→18,500円、熱風のアリーナ 16,100→16,000円。'
             'ハドウシーカー6,700・30th 17,500・ストームエメラルダ6,800・MEGAドリームex 10,500・151 39,000・'
             '超電ブレイカー23,600・OP-18 6,000・OP-05 38,100・EB-02 20,100・HEROINES PRECIOUS 12,500は据え置きです。'
             '全種「減額なし」で、表示は状態Sの価格。10万円以上で送料無料・到着日振込・承認時価格保証。'),
}
OT_N = {
    'id': 'notice-1207-1450-otachu',
    'date': SLOT,
    'shop': 'おたちゅう。秋葉原5号店',
    'storeId': 'otachu',
    'game': '',
    'title': 'おたちゅう：ポケカBOXは全142行据え置き、ワンピEB-05が6,000円に',
    'body': ('ポケカBOX買取表の全142行を再取得し、BOX価格は12/05表から変更なしでした。'
             'ページが12/06更新で表組みだけ変わったため自動監視が「ブラックボルト15,000→19,000」と誤検知しましたが、'
             '通常のブラックボルトは15,000円のままで、19,000円は別商品の「デラックス ブラックボルト」です'
             '（ホワイトフレア14,000／デラックス16,000も同様）。'
             'ワンピBOX表（12/05更新・行12/02）は値下げ＝EB-05 Heroines Edition vol.2 8,000→6,000円、'
             'EB-03 Heroines Edition 9,000→8,500円、OP-16 決戦の刻 7,000→6,500円。'
             'OP-18 6,000・OP-05 35,000・EB-02 22,000・PRB-01 16,000・OP-01 27,000は据え置きです。'),
}

d['meta']['notices'].insert(0, OT_N)
d['meta']['notices'].insert(0, SK_N)
d['notices'].insert(0, OT_N)
d['notices'].insert(0, SK_N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'シンソク 公式 郵送買取価格一覧 2026-12-07 14:43 JST（ポケカBOX 192件をtype=BOX&page=1〜5で全件、'
    'ワンピBOX 25件を全件取得。埋め込みJSONの状態S価格とブラウザ表示を照合。アビスアイ6,100・ニンジャスピナー6,000・'
    'ムニキスゼロ6,500・メガブレイブ6,400・メガシンフォニア6,000・ロケット団18,500・熱風16,000／'
    'https://shinsoku-tcg.com/yuso-kaitori）')
d['meta']['sources'].insert(
    1,
    'おたちゅう。秋葉原5号店 買取表 2026-12-07 14:43 JST（ポケカBOX 142行・Last Updated 12/06／'
    'ワンピBOX 26行・Last Updated 12/05・行12/02。12/06保存HTMLと行単位で照合し、ポケカは価格変動なし、'
    'ワンピはEB-05 6,000・EB-03 8,500・OP-16 6,500／'
    'https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/ ・'
    'https://otachu-akiba.com/1gocard/buying_price/onepiecscardgame-box/）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
