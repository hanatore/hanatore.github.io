# -*- coding: utf-8 -*-
"""2026-12-12 13:59枠: Web組10分監視（13:59検知）でシンソク・ブルロケの変動を反映。

取得（2026-12-12 14:00〜14:05 JST）:
  シンソク   /api/items 全件（88ページ・3,491件＝BOX 260・PSA 961・UNOPENED_OTHER 143 ほか）を
             ページ送りで全件取得し、収録31BOX＋PSA10 19枚と突合。実ページ /yuso-kaitori の¥表示で確認。
             収録内の変動はワンピBOX1件の値下がりのみ（OP-18 神の支配 5,900→5,800）。
             PSA10 19枚は据え置き（ロイヤルマスク085/SM-P PSA10は今回の3,491件に掲載なし＝前回値10,000,000を保持）。
  ブルロケ   /products 1〜10ページ・ユニーク182商品の data-product-price を全件読み、掲載38SKUと突合。
             3件変動＝EB-03 シュリンク有11,000→10,500・ムニキスゼロ シュリンク無6,400→6,200・
             ストームエメラルダ シュリンク有7,100→7,000。個別ページ（/products/229・/123・/1209）でも一致確認。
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

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/12 14:00再取得・一覧10ページ182商品／'
           '買取金額（税込）で掲載38SKUを照合）')
NOTE_SK = ('シンソク 12/12 14:00 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX18種・ワンピBOX12種・HEROINES PRECIOUS・PSA10 19枚を全件照合）')

# (boxId, cond, storeId, newPrice)
CHANGES = [
    ('op18', 'sealed', 'shinsoku', 5800),
    ('eb03', 'sealed', 'bluerocket', 10500),
    ('munikis', 'opened', 'bluerocket', 6200),
    ('stormemerald', 'sealed', 'bluerocket', 7000),
]

changes = []
for bid, cond, sid, new in CHANGES:
    box = next(b for b in d['boxes'] if b['id'] == bid)
    offer = next(o for o in box['offers'] if o['storeId'] == sid and (o.get('cond') or 'sealed') == cond)
    if offer['price'] != new:
        changes.append([box['name'], cond, sid, offer['price'], new])
    offer['price'] = new
    offer['asOf'] = TODAY
    offer['source'] = 'actual'
    offer['sourceUrl'] = U_SK if sid == 'shinsoku' else U_BR
    offer['note'] = NOTE_SK if sid == 'shinsoku' else NOTE_BR

print('changes', changes)
assert len(changes) == 4, 'expected 4 changes - abort'

sn = {s['id']: s['short'] for s in d['stores']}


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    return [(sn[o['storeId']], o['price']) for o in offs]


lines = []
for bid, cond, sid, new in CHANGES:
    a = ranks(before, bid, cond)
    c = ranks(d, bid, cond)
    old = next(p for s, p in a if s == sn[sid])
    ro = 1 + sum(1 for s, p in a if p > old)
    rn = 1 + sum(1 for s, p in c if p > new)
    ties = [s for s, p in c if p == new and s != sn[sid]]
    name = next(b['name'] for b in d['boxes'] if b['id'] == bid)
    label = name + ('（シュリンク有）' if cond == 'sealed' else '（シュリンク無）')
    lines.append((label, sn[sid], old, new, ro, rn, len(c), ties))
    print(f'{label} {sn[sid]}: {old}->{new} rank {ro}->{rn}/{len(c)} ties={ties}')

NOTICE = {
    'id': 'notice-1212-1400-web',
    'date': '12/12 14:00',
    'shop': 'ブルロケ・シンソク',
    'storeId': 'bluerocket',
    'game': '',
    'title': ('シンソク・ブルロケ 12/12 14:00：4SKU値下がり（ブルロケ EB-03 11,000→10,500・'
              'ムニキスゼロ無6,400→6,200・ストームエメラルダ有7,100→7,000、シンソク OP-18 5,900→5,800）。'
              '他84件は据え置き'),
    'body': (
        '13:59のWeb組10分監視で、シンソクとブルロケの2店に同時に変更を検知しました。'
        'ブルロケは公式 /products を1〜10ページ取り直し（ユニーク182商品。「買取金額（税込）」の'
        'data-product-price を全件読み、掲載38SKUを1件ずつ突合）、3件が値下がりです。'
        + '／'.join(
            f'{n} {o:,}→{p:,}円（{ro}位→{rn}位／{tot}店中' +
            ('、' + '・'.join(t) + 'と同額' if t else '単独') + '）'
            for n, s_, o, p, ro, rn, tot, t in [l for l in lines if l[1] == 'ブルロケ秋葉原']
        ) + '。'
        'EB-03は1位タイから7位タイへ、ムニキスゼロ シュリンク無は2位から4位タイ、'
        'ストームエメラルダ シュリンク有は2位から3位タイ（シンソク7,000円と同額）になりました。'
        'EB-03の商品ページ（/products/229）・ムニキスゼロ無（/products/123）・ストームエメラルダ有'
        '（/products/1209）でも「買取価格（税込）」表示と一致を確認。'
        '他35SKU（30th CELEBRATION 18,800/17,200・アビスアイ 7,200/6,600・ムニキスゼロ有7,300・'
        'メガドリームex 11,000/10,100・メガブレイブ 8,000/7,300・メガシンフォニア 7,300/6,000・'
        'ブラックボルト 19,400/17,000・ホワイトフレア 18,500/16,000・ロケット団の栄光 18,200/16,500・'
        '熱風のアリーナ 16,200/15,000・テラスタルフェスex 15,100/14,100・超電ブレイカー 22,000/21,000・'
        '楽園ドラゴーナ 14,700/14,000・151 38,000/30,000・ワンピBOX8種 OP-01 28,200〜OP-05 38,000）は据え置きです。'
        'シンソクは /api/items を全88ページ・3,491件（BOX260・PSA961・UNOPENED_OTHER 143ほか）'
        'ページ送りで全件取得し、収録31BOXとPSA10 19枚を突合。収録内の変動はワンピBOX1件の値下がりだけで、'
        'OP-18 神の支配 5,900→5,800円（14店中10位のまま、買取ルデヤ5,800円と同額）です。'
        '実ページ /yuso-kaitori/onepiece の「¥5,800」表示とも一致。ポケカBOX18種（30th CELEBRATION 18,800・'
        'ハドウシーカー6,500・アビスアイ7,300・ムニキスゼロ7,400・メガブレイブ8,000・ホワイトフレア18,300・'
        '151 39,000ほか）・ワンピBOXの他11種（OP-17 8,300・OP-16 7,200・EB-05 8,100・PRB-01 17,800ほか）・'
        'HEROINES PRECIOUS 11,500・PSA10 19枚は据え置きです（PSA10のロイヤルマスク085/SM-P 10,000,000円は'
        '今回の全件リストに掲載が無いため前回確認値をそのまま保持）。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
    ),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('ブルロケ秋葉原 公式商品ページ 2026-12-12 14:00 JST（/products 1〜10ページ・ユニーク182商品の'
     '「買取金額（税込）」を全件読み、掲載38SKUを照合。変動3件＝EB-03 シュリンク有11,000→10,500・'
     'ムニキスゼロ シュリンク無6,400→6,200・ストームエメラルダ シュリンク有7,100→7,000。'
     '/products/229・/123・/1209 の「買取価格（税込）」表示と一致確認／https://bluerocket-tcg.com/products'),
    ('シンソク 郵送買取価格一覧 2026-12-12 14:00〜14:05再取得（/api/items を全88ページ・3,491件＝BOX260・'
     'PSA961・UNOPENED_OTHER 143ほかページ送りで全件取得し、収録31BOX・PSA10 19枚を突合。'
     '収録内の変動はワンピBOX1件＝OP-18 神の支配5,900→5,800（14店中10位のまま・買取ルデヤと同額）。'
     '実ページ /yuso-kaitori/onepiece の¥5,800表示と一致。PSA10はロイヤルマスク085/SM-Pが全件リストに'
     '掲載なしのため前回値10,000,000を保持／https://shinsoku-tcg.com/yuso-kaitori'),
]

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 14:00再取得（182商品・掲載38SKU）。3件値下がり＝EB-03 シュリンク有11,000→10,500'
                     '（1位/15→7位タイ/15、アムタフ大須・買取番長と同額）、ムニキスゼロ シュリンク無6,400→6,200'
                     '（2位/11→4位タイ/11、買取番長と同額）、ストームエメラルダ シュリンク有7,100→7,000'
                     '（2位/20→3位タイ/20、シンソクと同額）。個別ページ /products/229・/123・/1209 でも一致確認。'
                     '他35SKUは据え置き。')
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 14:00のWeb組監視で検知し、/api/items を全88ページ・3,491件（BOX260・PSA961・'
                     'UNOPENED_OTHER 143ほか）ページ送りで全件取得し、収録31BOXとPSA10 19枚を突合。'
                     '収録内の変動はワンピBOX1件の値下がり＝OP-18 神の支配5,900→5,800（14店中10位のまま、'
                     '買取ルデヤ5,800と同額）。実ページ /yuso-kaitori/onepiece の¥5,800表示と一致。'
                     'ポケカBOX18種・ワンピBOXの他11種・HEROINES PRECIOUS 11,500・PSA10 19枚は据え置き'
                     '（ロイヤルマスク085/SM-P PSA10は全件リストに掲載が無く前回値10,000,000を保持）。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
