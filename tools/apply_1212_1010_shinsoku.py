# -*- coding: utf-8 -*-
"""2026-12-12 10:10枠: Web組10分監視（10:09検知）でシンソクの変動を反映。

取得（2026-12-12 10:12〜10:16 JST）:
  シンソク /api/items（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件）
           10:09時点の変動は収録済みSKUでBOX1件のみ（OP-18 神の支配 6,100→5,900）。
           変動は /yuso-kaitori/onepiece の一覧カード（¥5,900・減額なし・BOX）と
           __next_f の postal_purchase_price_s=5900 の両方で一致確認。
           未収録PSA4枚（リザードンex SAR 78,500→75,600 等）の値下がりは収録外のため反映しない。
"""
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work/shinsoku-1212-1010')
TODAY = '2026-12-12'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK = ('シンソク 12/12 10:10 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・'
           'HEROINES PRECIOUS・PSA10 19枚を全件照合）')

API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))
sk_op18 = None
for it in API['ワンピース_BOX']:
    if it['id'] == 'IAX2600021524':
        sk_op18 = int(it['postal_purchase_price_s'])
if sk_op18 is None:
    raise SystemExit('shinsoku OP-18 not found in api')

changes = []
box = next(b for b in d['boxes'] if b['id'] == 'op18')
offer = next(o for o in box['offers'] if o['storeId'] == 'shinsoku' and (o.get('cond') or 'sealed') == 'sealed')
if offer['price'] != sk_op18:
    changes.append([box['name'], 'sealed', offer['price'], sk_op18])
offer['price'] = sk_op18
offer['asOf'] = TODAY
offer['source'] = 'actual'
offer['sourceUrl'] = U_SK
offer['note'] = NOTE_SK


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    sn = {s['id']: s['short'] for s in doc['stores']}
    return [(sn[o['storeId']], o['price']) for o in offs]


ob = ranks(before, 'op18', 'sealed')
nb = ranks(d, 'op18', 'sealed')
old_price, new_price = changes[0][2], changes[0][3]
old_rank = ob.index(('シンソク', old_price)) + 1
new_rank = nb.index(('シンソク', new_price)) + 1
total = len(nb)
top = nb[:4]
print('changes', changes)
print(f'OP-18 shinsoku {old_price}->{new_price} rank {old_rank} -> {new_rank} /{total}')
print('top', top)
print('ties at new price:', [x[0] for x in nb if x[1] == new_price])

NOTICE = {
    'id': 'notice-1212-1010-shinsoku',
    'date': '12/12 10:10',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'onepiece',
    'title': f'シンソク 12/12 10:10：OP-18 神の支配 {old_price:,}→{new_price:,}円（{old_rank}位→{new_rank}位／{total}店中）。本文の他の収録SKUは据え置き',
    'body': (
        '10:09のWeb組10分監視でシンソクの買取価格一覧に変更を検知し、公式 /api/items で取り直しました（10:12〜10:16）。'
        'ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS1件・ポケカPSA10 790件を全件取得し、'
        'ハナトレ掲載の31BOX（ポケカ18・ワンピ12・HEROINES）とPSA10 19枚を1件ずつ突合した結果、'
        f'収録済みで動いたのはワンピBOXの OP-18 神の支配 が {old_price:,}→{new_price:,}円（{old_rank}位→{new_rank}位／{total}店中、'
        f'5,900円は買取ルデヤ5,800円のすぐ上）の1件だけでした。'
        f'一覧ページ（/yuso-kaitori/onepiece）の ¥{new_price:,} 表示と状態S価格の両方で一致を確認しています。'
        'ポケカBOX192種・ワンピBOXの他11種・HEROINES PRECIOUS・PSA10 19枚は据え置き。'
        'なお同じ10:09時点で未収録のPSA10 4枚（リザードンex【SAR】78,500→75,600円、ミュウツー＆ミュウGX(SA) 395,000→393,000円、'
        'ソルガレオ＆ルナアラGX(SA) 64,500→62,500円、カスミのおねがい 51,400→49,100円）が値下がりしていましたが、'
        'ハナトレ未収録のため反映していません。'
    ),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-12 10:12〜10:16再取得（/api/items でポケカBOX192・ワンピBOX25・'
     'HEROINES 1・PSA10 790を全件取得し、掲載31BOX・PSA10 19枚と突合。'
     '収録内の変動はOP-18 神の支配 6,100→5,900円のみ。一覧の¥5,900表示と状態S価格で一致確認／'
     'https://shinsoku-tcg.com/yuso-kaitori）'),
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 10:10のWeb組監視で検知し、/api/items の全件（ポケカBOX192・ワンピBOX25・HEROINES 1・'
                     'PSA10 790）を再取得。収録内の変動はOP-18 神の支配 6,100→5,900円（8位→10位）のみ。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
