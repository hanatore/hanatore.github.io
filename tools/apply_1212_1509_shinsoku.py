# -*- coding: utf-8 -*-
"""2026-12-12 15:09枠: Web組10分監視（15:09検知）でシンソクの変動を反映。

取得（2026-12-12 15:10〜15:18 JST）:
  シンソク /api/items 全88ページ・3,491件（BOX260・PSA961・UNOPENED_OTHER 143 ほか）を
  ページ送りで全件取得し、収録31BOX＋PSA10 19枚を1件ずつ突合。
  収録内の変動はポケカBOX2件の値上がり＝ハドウシーカー6,500→6,600・メガシンフォニア7,300→7,400。
  実ページ /yuso-kaitori（ポケカ40カード）の¥6,600・¥7,400表示と __next_f の
  postal_purchase_price_s で一致確認。サイト内検索（/api/items?query=）でも同額を確認。
  /yuso-kaitori/onepiece の40商品も突合し、ワンピBOX12種＋HEROINES PRECIOUS 11,500は据え置き。
  PSA10 19枚は型番＋PSA10タグ一致の18枚が据え置き。ロイヤルマスク085/SM-PのPSA10は
  今回の3,491件に掲載が無い（PSA9 3,420,000・未鑑定4,100,000のみ）ため前回確認値10,000,000を保持。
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
NOTE_SK = ('シンソク 12/12 15:09 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX18種・ワンピBOX12種・HEROINES PRECIOUS・PSA10 19枚を全件照合）')

# (boxId, cond, storeId, newPrice)  —— 実ページ・/api/items・サイト内検索で確認した実値のみ
CHANGES = [
    ('hadou', 'sealed', 'shinsoku', 6600),
    ('megasymphonia', 'sealed', 'shinsoku', 7400),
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
    offer['sourceUrl'] = U_SK
    offer['note'] = NOTE_SK

print('changes', changes)
assert len(changes) == 2, 'expected 2 changes - abort'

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
    ties_old = [s for s, p in a if p == old and s != sn[sid]]
    ties = [s for s, p in c if p == new and s != sn[sid]]
    name = next(b['name'] for b in d['boxes'] if b['id'] == bid)
    lines.append((name, sn[sid], old, new, ro, rn, len(c), ties, ties_old))
    print(f'{name} {sn[sid]}: {old}->{new} rank {ro}->{rn}/{len(c)} ties={ties} (old ties {ties_old})')

NOTICE = {
    'id': 'notice-1212-1509-shinsoku',
    'date': '12/12 15:09',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': ('シンソク 12/12 15:09：ポケカBOX2件値上がり（ハドウシーカー 6,500→6,600円で3位タイ、'
              'メガシンフォニア 7,300→7,400円で2位）。他29BOXとPSA10 19枚は据え置き'),
    'body': (
        '15:09のWeb組10分監視でシンソクの買取価格一覧に変更を検知し、公式 /api/items を全88ページ・'
        '3,491件（BOX260・PSA961・UNOPENED_OTHER 143ほか）ページ送りで全件取得して、'
        'ハナトレ掲載の31BOX（ポケカ18・ワンピ12・HEROINES PRECIOUS）とPSA10 19枚を1件ずつ突合しました（15:10〜15:18）。'
        '収録済みで動いたのはポケカBOXの2件だけです。'
        'ハドウシーカー（M7）6,500→6,600円（7位タイ→3位タイ／18店中、EXPO大須・ラントゥ・ネクストジェン・買取サムライと同額。'
        '1位は買取番長6,800円、2位ホムラ秋葉原6,700円）／'
        'メガシンフォニア（M1S）7,300→7,400円（2位タイ→2位単独／19店中、1位は買取ひよこ7,600円）。'
        'ハドウシーカーは11/30の6,000円台から上げ続けている形で、今回は2位のホムラ秋葉原まであと100円です。'
        '実ページ /yuso-kaitori のポケカ40カードでも「¥6,600」「¥7,400」の表示と __next_f の '
        'postal_purchase_price_s（6600／7400）が一致し、サイト内検索（/api/items?query=）でも同額を確認しました。'
        '他のポケカBOX16種（30th CELEBRATION 18,800・ストームエメラルダ7,000・アビスアイ7,300・ムニキスゼロ7,400・'
        'MEGAドリームex 10,800・インフェルノX 14,300・メガブレイブ8,000・ブラックボルト19,300・ホワイトフレア18,300・'
        'ロケット団の栄光18,200・熱風のアリーナ16,200・テラスタルフェスex 14,600・超電ブレイカー23,000・'
        '楽園ドラゴーナ14,000・151 39,000・ニンジャスピナー6,700）、'
        'ワンピBOX12種（OP-18 5,800・EB-05 8,100・OP-17 8,300・OP-16 7,200・EB-04 11,800・EB-03 10,600・'
        'PRB-02 9,100・EB-02 20,100・PRB-01 17,800・EB-01 17,300・OP-05 38,100・OP-01 28,200）と'
        'HEROINES PRECIOUS 11,500円は据え置きです（/yuso-kaitori/onepiece の40商品とも一致）。'
        'PSA10は型番＋PSA10タグが一意に一致した18枚（リーリエ397/SM-P 9,100,000・アセロラ395/SM-P 2,750,000・'
        'リーリエ119/114 2,150,000 ほか）がすべて据え置き。ロイヤルマスク085/SM-PのPSA10は今回の全件リストに'
        '掲載が無い（PSA9 3,420,000円・未鑑定4,100,000円のみ）ため前回確認値10,000,000円をそのまま保持しています。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
    ),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-12 15:10〜15:18再取得（/api/items を全88ページ・3,491件＝BOX260・'
     'PSA961・UNOPENED_OTHER 143ほかページ送りで全件取得し、収録31BOX・PSA10 19枚を突合。'
     '収録内の変動はポケカBOX2件＝ハドウシーカー6,500→6,600・メガシンフォニア7,300→7,400。'
     '実ページ /yuso-kaitori の¥6,600・¥7,400表示と __next_f の状態S価格、サイト内検索で一致確認。'
     'ワンピBOX12種とHEROINES PRECIOUS 11,500は据え置き。PSA10は18枚据え置き／'
     'https://shinsoku-tcg.com/yuso-kaitori）'),
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 15:09のWeb組監視で検知し、/api/items を全88ページ・3,491件（BOX260・PSA961・'
                     'UNOPENED_OTHER 143ほか）ページ送りで全件取得し、収録31BOXとPSA10 19枚を突合。'
                     '収録内の変動はポケカBOX2件の値上がり＝ハドウシーカー6,500→6,600（7位タイ→3位タイ/18、'
                     'EXPO大須・ラントゥ・ネクストジェン・買取サムライと同額）・メガシンフォニア7,300→7,400'
                     '（2位タイ→2位単独/19、1位買取ひよこ7,600）。実ページ /yuso-kaitori の¥6,600・¥7,400表示と'
                     '__next_f の状態S価格、サイト内検索で一致。ワンピBOX12種・HEROINES PRECIOUS 11,500・'
                     'PSA10 19枚（18枚一致＋ロイヤルマスク085は掲載なしで前回値保持）は据え置き。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
