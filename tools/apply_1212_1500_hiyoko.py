# -*- coding: utf-8 -*-
"""2026-12-12 15:00枠（買取ひよこ 15時確認タスク）: 買取ひよこの12/12「本日の買取価格」表を反映。

確認元（2026-12-12 15:05〜15:15 JST）:
  買取ひよこ X 12/12 13:36「🔥郵送買取🔥 本日の買取価格」表（画像4枚）
    https://x.com/kaitorihiyoko/status/2131609141760450790
    画像は pbs.twimg.com の name=orig（513x532 / 516x322 / 615x711 / 617x392）で原寸DLし、
    4倍拡大して商品名列と価格を1件ずつ目視照合。左表のBOX列は「シュリンク付き/シュリンクなし」の
    併記（例 ハドウシーカー 6400/6200）、単一値の行はシュリンク付きのみ。
  買取ひよこ X 12/12 13:50「本日の買取強化品」30th CELEBRATION 値上げポスト
    https://x.com/kaitorihiyoko/status/2131612735666524517
    BOX（シュリンクあり）19,400円／（なし）17,600円／1パック380円 → 表の19400/17600と一致。
  買取ひよこ X 12/12 14:47「現在こちら買取受付終了となっております。」
    https://x.com/kaitorihiyoko/status/2131627060976300266
    リプライ元は 12/11 の「ONE PIECE magazine 特集 ヒロインズ 021 カード付き同梱版」900円ポスト。
    収録SKU（ポケカ・ワンピBOX/PSA10）ではない単品の受付終了のため data.json の価格・条件は変更しない。

反映（すべて hiyoko・type buy）:
  値変更 13件 = ポケカBOX 8件（ハドウシーカー有6,600→6,400・30th 有19,100→19,400/無17,200→17,600・
    ストームエメラルダ有7,500→7,200・アビスアイ有6,800→7,300・ニンジャスピナー有6,700→6,900・
    ムニキスゼロ有6,900→7,300・インフェルノX有15,900→14,800・メガブレイブ有7,800→8,300）
    ＋ワンピBOX 4件（OP-17 8,400→8,200・OP-16 8,000→8,100・OP-18 7,300→6,500・EB-05 8,700→8,000）
  新規 6件 = 表で初めて「シュリンクなし」が出たBOX（ストームエメラルダ6,500・アビスアイ6,300・
    ニンジャスピナー6,100・ムニキスゼロ6,300・メガブレイブ7,600・メガシンフォニア6,400）
  据え置き = MEGAドリームex 11,100・メガシンフォニア有7,600・ブラックボルト19,000・ホワイトフレア18,500・
    ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・超電ブレイカー24,500・
    楽園ドラゴーナ14,000・151 37,500・OP-01 30,500・OP-05 39,000・EB-01 20,000・EB-02 23,500・
    EB-03 10,800・EB-04 12,700・PRB-01 18,000・PRB-02 8,500・HEROINES PRECIOUS 15,300
"""
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-12'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_TABLE = 'https://x.com/kaitorihiyoko/status/2131609141760450790'
NOTE_TABLE = ('買取ひよこ X 12/12 13:36「本日の買取価格」表（画像4枚を原寸DL→4倍拡大で'
              '商品名と価格を1件ずつ目視照合／BOX単価はシュリンク付き・なしの併記値）')

# (boxId, cond, newPrice, isNew)
CHANGES = [
    ('hadou', 'sealed', 6400, False),
    ('30th', 'sealed', 19400, False),
    ('30th', 'opened', 17600, False),
    ('stormemerald', 'sealed', 7200, False),
    ('stormemerald', 'opened', 6500, True),
    ('abysseye', 'sealed', 7300, False),
    ('abysseye', 'opened', 6300, True),
    ('ninjaspinner', 'sealed', 6900, False),
    ('ninjaspinner', 'opened', 6100, True),
    ('munikis', 'sealed', 7300, False),
    ('munikis', 'opened', 6300, True),
    ('megabrave', 'sealed', 8300, False),
    ('megabrave', 'opened', 7600, True),
    ('megasymphonia', 'opened', 6400, True),
    ('infernox', 'sealed', 14800, False),
    ('op17', 'sealed', 8200, False),
    ('op16', 'sealed', 8100, False),
    ('op18', 'sealed', 6500, False),
    ('eb05', 'sealed', 8000, False),
]

changes = []
added = []
for bid, cond, new, is_new in CHANGES:
    box = next(b for b in d['boxes'] if b['id'] == bid)
    offer = next((o for o in box['offers']
                  if o['storeId'] == 'hiyoko' and o.get('type') == 'buy'
                  and (o.get('cond') or 'sealed') == cond), None)
    if offer is None:
        assert is_new, f'{bid} {cond} offer missing but not flagged new - abort'
        offer = {'storeId': 'hiyoko', 'type': 'buy', 'cond': cond, 'price': new,
                 'asOf': TODAY, 'source': 'actual', 'sourceUrl': U_TABLE,
                 'note': NOTE_TABLE}
        box['offers'].append(offer)
        added.append((box['name'], cond, new))
        continue
    if offer['price'] != new:
        changes.append([box['name'], bid, cond, offer['price'], new])
    else:
        print('NO-CHANGE (already equal):', box['name'], cond, new)
    offer['price'] = new
    offer['asOf'] = TODAY
    offer['source'] = 'actual'
    offer['sourceUrl'] = U_TABLE
    offer['note'] = NOTE_TABLE

print('changes', len(changes))
for c in changes:
    print('  ', c)
print('added', len(added))
for a in added:
    print('  ', a)
assert len(changes) == 13, 'expected 13 price changes - abort'
assert len(added) == 6, 'expected 6 new opened offers - abort'

sn = {s['id']: s['short'] for s in d['stores']}


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o.get('type') == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    return [(sn[o['storeId']], o['price']) for o in offs]


lines = []
for name, bid, cond, old, new in changes:
    a = ranks(before, bid, cond)
    c = ranks(d, bid, cond)
    ro = 1 + sum(1 for s, p in a if p > old)
    rn = 1 + sum(1 for s, p in c if p > new)
    ties = [s for s, p in c if p == new and s != sn['hiyoko']]
    label = name + ('（シュリンク有）' if cond == 'sealed' else '（シュリンク無）')
    lines.append((label, old, new, ro, rn, len(c), ties))
    print(f'{label}: {old:,}->{new:,} rank {ro}->{rn}/{len(c)} ties={ties}')

for name, cond, new in added:
    c = ranks(d, next(b['id'] for b in d['boxes'] if b['name'] == name), cond)
    rn = 1 + sum(1 for s, p in c if p > new)
    ties = [s for s, p in c if p == new and s != sn['hiyoko']]
    print(f'NEW {name}（{"有" if cond == "sealed" else "無"}）{new:,} rank {rn}/{len(c)} ties={ties}')

NOTICE = {
    'id': 'notice-1212-1500-hiyoko',
    'date': '12/12 15:00',
    'shop': '買取ひよこ',
    'storeId': 'hiyoko',
    'game': '',
    'title': ('買取ひよこ 12/12 13:36表：13件値動き（30th 有19,400・無17,600で1位、'
              'アビスアイ7,300・ニンジャスピナー6,900・ムニキスゼロ7,300・メガブレイブ8,300・'
              'ハドウ6,400・ストームエメラルダ7,200・インフェルノX 14,800、ワンピ OP-16 8,100・'
              'OP-17 8,200・OP-18 6,500・EB-05 8,000）。シュリンク無6件を新規収録'),
    'body': (
        '買取ひよこが12/12 13:36に「本日の買取価格」表（画像4枚）を出しました。'
        '画像を原寸（513×532・516×322・615×711・617×392）で落として4倍に拡大し、商品名列と価格を1件ずつ目視で照合しています。'
        '13:50の30th CELEBRATION値上げポスト（BOX シュリンクあり19,400円・なし17,600円・パック380円）とも一致しました。'
        '値動きは13件です。'
        + '／'.join(
            f'{n} {o:,}→{p:,}円（{ro}位→{rn}位／{tot}店中'
            + ('、' + '・'.join(t) + 'と同額' if t else '単独') + '）'
            for n, o, p, ro, rn, tot, t in lines
        ) + '。'
        'あわせて、表で「シュリンクなし」価格が初めて出た6BOX（ストームエメラルダ6,500・アビスアイ6,300・'
        'ニンジャスピナー6,100・ムニキスゼロ6,300・メガブレイブ7,600・メガシンフォニア6,400）を新規収録しました。'
        '据え置きは MEGAドリームex 11,100・メガシンフォニア有7,600・ブラックボルト19,000・ホワイトフレア18,500・'
        'ロケット団の栄光18,500・熱風のアリーナ16,000・テラスタルフェスex 14,300・超電ブレイカー24,500・'
        '楽園ドラゴーナ14,000・151 37,500・OP-01 30,500・OP-05 39,000・EB-01 20,000・EB-02 23,500・'
        'EB-03 10,800・EB-04 12,700・PRB-01 18,000・PRB-02 8,500・HEROINES PRECIOUS 15,300です。'
        'なお14:47の「現在こちら買取受付終了となっております。」は、12/11に出ていた'
        '「ONE PIECE magazine 特集 ヒロインズ 021 カード付き同梱版」900円ポストへの返信で、'
        'ハナトレに収録しているBOX・PSA10とは別の単品の受付終了でした（全体の受付終了ではありません）。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
    ),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('買取ひよこ X 12/12 13:36「本日の買取価格」表 2026-12-12 15:05〜15:15 JST確認'
     '（画像4枚を pbs.twimg.com name=orig で原寸DL＝513x532/516x322/615x711/617x392、4倍拡大で'
     '商品名と価格を1件ずつ目視照合。ポケカBOX 13件値動き＋シュリンク無6件新規、ワンピBOX 4件値動き、'
     'その他のBOX/デッキ・ドラゴンボール・ガンダム等は収録外。13:50の30th値上げポスト'
     '（19,400/17,600・パック380）と一致／https://x.com/kaitorihiyoko/status/2131609141760450790'),
    ('買取ひよこ X 12/12 14:47「現在こちら買取受付終了となっております。」をリプライ元まで確認'
     '（12/11の「ONE PIECE magazine 特集 ヒロインズ 021 カード付き同梱版」900円ポストへの返信。'
     '収録SKUではない単品の受付終了で、全体の受付終了ではない／'
     'https://x.com/kaitorihiyoko/status/2131627060976300266）'),
]

for s in d['stores']:
    if s['id'] == 'hiyoko':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12は13:36に「本日の買取価格」表（画像4枚）が出て、13:50に30th CELEBRATIONの'
                     '値上げポスト（BOX 有19,400/無17,600・パック380）。表で13件値動き＝30th 有19,100→19,400・'
                     '無17,200→17,600、ハドウシーカー有6,600→6,400、ストームエメラルダ有7,500→7,200、'
                     'アビスアイ有6,800→7,300、ニンジャスピナー有6,700→6,900、ムニキスゼロ有6,900→7,300、'
                     'インフェルノX 15,900→14,800、メガブレイブ有7,800→8,300、OP-16 8,000→8,100・'
                     'OP-17 8,400→8,200・OP-18 7,300→6,500・EB-05 8,700→8,000。'
                     '表でシュリンクなし価格が初めて出た6BOX（ストームエメラルダ6,500・アビスアイ6,300・'
                     'ニンジャスピナー6,100・ムニキスゼロ6,300・メガブレイブ7,600・メガシンフォニア6,400）を新規収録。'
                     '14:47の「現在こちら買取受付終了となっております。」は12/11の「ONE PIECE magazine 特集 '
                     'ヒロインズ 021 カード付き同梱版」（900円）への返信で、収録SKUには影響なし（全体の受付終了ではない）。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
