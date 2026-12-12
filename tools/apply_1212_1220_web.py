# -*- coding: utf-8 -*-
"""2026-12-12 12:19枠: Web組10分監視（12:19検知）でシンソク・海峡通信の変動を反映。

取得（2026-12-12 12:20〜12:23 JST）:
  シンソク   /api/items 全件（価格降順3,200件・BOX 259件を含む）＋実ページ
             /yuso-kaitori（ポケカ5ページ167商品）・/yuso-kaitori/onepiece（40商品）の¥表示。
             掲載31BOX（ポケカ18・ワンピ12・HEROINES 1）とPSA10 19枚を全件突合。
             収録内の変動はポケカBOX5件の値上がりのみ（アビスアイ7,200→7,300・ムニキスゼロ7,300→7,400・
             インフェルノX 14,000→14,300・メガブレイブ7,900→8,000・ホワイトフレア18,000→18,300）。
             PSA10 19枚は据え置き（ロイヤルマスク085/SM-P PSA10 10,000,000はサイト内検索で確認）。
  海峡通信   公式ポケモンTCG買取表 更新日:2026年12月12日・全31商品2ページ（2ページ目はブラウザでページャー2）。
             掲載5BOX（ハドウシーカー6,000・30th 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・
             151 40,500）は据え置き。BOX枠のない30th カードセット9種セットが12,300→12,500のみ。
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
U_KK = 'https://www.mobile-ichiban.com/Prod/3/04'
NOTE_SK = ('シンソク 12/12 12:20 郵送買取価格一覧（実ページ¥表示と状態S・減額なしで一致／'
           'ポケカBOX18種・ワンピBOX12種・HEROINES PRECIOUS・PSA10 19枚を全件照合）')

NEW_SK = {
    'abysseye': 7300,
    'munikis': 7400,
    'infernox': 14300,
    'megabrave': 8000,
    'whiteflare': 18300,
}

changes = []
for bid, new in NEW_SK.items():
    box = next(b for b in d['boxes'] if b['id'] == bid)
    offer = next(o for o in box['offers'] if o['storeId'] == 'shinsoku' and (o.get('cond') or 'sealed') == 'sealed')
    if offer['price'] != new:
        changes.append([box['name'], offer['price'], new])
    offer['price'] = new
    offer['asOf'] = TODAY
    offer['source'] = 'actual'
    offer['sourceUrl'] = U_SK
    offer['note'] = NOTE_SK


def ranks(doc, bid, cond='sealed'):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    sn = {s['id']: s['short'] for s in doc['stores']}
    return [(sn[o['storeId']], o['price']) for o in offs]


def crand(prices, val):
    # competition rank: 1 + number of prices strictly higher
    return 1 + sum(1 for p in prices if p > val)


lines = []
for bid in NEW_SK:
    ob = ranks(before, bid)
    nb = ranks(d, bid)
    old_price = next(p for s, p in ob if s == 'シンソク')
    new_price = next(p for s, p in nb if s == 'シンソク')
    old_rank = crand([p for s, p in ob], old_price)
    new_rank = crand([p for s, p in nb], new_price)
    ties = [s for s, p in nb if p == new_price]
    name = next(b['name'] for b in d['boxes'] if b['id'] == bid)
    lines.append((name, old_price, new_price, old_rank, new_rank, len(nb), ties))
    print(f'{name}: {old_price}->{new_price} rank {old_rank}->{new_rank}/{len(nb)} ties={ties}')

print('changes', changes)
assert changes, 'no price change found - abort'

title_bits = '・'.join(f'{n} {o:,}→{p:,}' for n, o, p, *_ in lines)
NOTICE = {
    'id': 'notice-1212-1220-shinsoku',
    'date': '12/12 12:20',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': f'シンソク 12/12 12:20：ポケカBOX5件値上がり（{title_bits}）。メガブレイブは8,000でブルロケと1位タイ、アビスアイ7,300は単独1位',
    'body': (
        '12:19のWeb組10分監視で、シンソクと海峡通信の2店に同時に変更を検知しました。'
        'シンソクは /api/items の全件（価格降順3,200件・BOX259件を含む）と実ページ /yuso-kaitori（ポケカ5ページ167商品）・'
        '/yuso-kaitori/onepiece（40商品）の¥表示を12:20〜12:23に取り直し、掲載31BOXとPSA10 19枚を1件ずつ突合。'
        '収録内で動いたのはポケカBOX5件の値上がりだけでした。'
        + '／'.join(
            f'{n} {o:,}→{p:,}円（{orank}位→{nrank}位／{tot}店中{ "、" + "・".join(t) + "と同額" if len(t) > 1 else "単独"}）'
            for n, o, p, orank, nrank, tot, t in lines
        )
        + '。メガブレイブは8,000円でブルロケと1位タイ（1位→1位タイ）、アビスアイは7,300円で単独1位（1位タイ→単独1位）、'
        'ムニキスゼロは7,400円で単独2位（フルアヘッド8,000円の下）、インフェルノX 14,300円は5位のまま、'
        'ホワイトフレア18,300円は10位（9位までは18,500円以上）です。'
        '他のポケカ13BOX（ハドウシーカー6,500・30th CELEBRATION 18,800・ストームエメラルダ7,000・ニンジャスピナー6,700・'
        'MEGAドリームex 10,800・メガシンフォニア7,300・ブラックボルト19,300・ロケット団の栄光18,200・熱風のアリーナ16,200・'
        'テラスタルフェスex 14,600・超電ブレイカー23,000・楽園ドラゴーナ14,000・151 39,000）、ワンピBOX12種、'
        'HEROINES PRECIOUS 11,500円、PSA10 19枚は据え置き（ロイヤルマスク085/SM-P PSA10 10,000,000円はサイト内検索で確認）。'
        '海峡通信は更新日:2026年12月12日の表を全31商品2ページ取り直し、掲載5BOX（ハドウシーカー6,000・30th CELEBRATION 15,000・'
        'ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500）は据え置きで、BOX枠のない30th CELEBRATION カードセット'
        '9種セットが12,300→12,500円に上がっただけでした（店舗noteに反映）。'
    ),
}

for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-12 12:20〜12:23再取得（/api/items 全件＝価格降順3,200件・BOX259件と、'
     '実ページ /yuso-kaitori のポケカ5ページ167商品・/yuso-kaitori/onepiece 40商品の¥表示を突合。掲載31BOX・PSA10 19枚を照合し、'
     '収録内の変動はポケカBOX5件＝アビスアイ7,200→7,300（単独1位）・ムニキスゼロ7,300→7,400（単独2位）・'
     'インフェルノX 14,000→14,300（5位）・メガブレイブ7,900→8,000（ブルロケと1位タイ）・ホワイトフレア18,000→18,300（10位）。'
     'PSA10はロイヤルマスク085/SM-P 10,000,000を含め19枚据え置き／https://shinsoku-tcg.com/yuso-kaitori'),
    ('海峡通信（モバイル一番）名古屋大須店 公式サイト 2026-12-12 12:20 JST（ポケモン トレーディングカード買取表 '
     '更新日:2026年12月12日・全31商品2ページ。1ページ目20件はcurl実HTML、2ページ目11件はブラウザでページャー2を押して取得し1商品ずつ照合。'
     '掲載5BOX＝ハドウシーカー シュリンク付き6,000・30th CELEBRATION 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・'
     '151 40,500は据え置き。BOX枠のない30th CELEBRATION カードセット9種セットが12,300→12,500。エーフィ・ブラッキー9,000・'
     'FUTURISTIC BOX 40,000、2ページ目11件（ダークファンタズマ18,500ほか）は変動なし。Pokemon GO Plus+は6,000（トレカ対象外）'
     '／https://www.mobile-ichiban.com/Prod/3/04'),
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 12:20のWeb組監視で検知し、/api/items 全件（価格降順3,200件・BOX259件）と実ページ'
                     '（/yuso-kaitori ポケカ5ページ167商品・/yuso-kaitori/onepiece 40商品）を再取得。ポケカBOX5件が値上がり＝'
                     'アビスアイ7,200→7,300（単独1位）・ムニキスゼロ7,300→7,400（単独2位）・インフェルノX 14,000→14,300（5位のまま）・'
                     'メガブレイブ7,900→8,000（ブルロケと1位タイ）・ホワイトフレア18,000→18,300（10位のまま）。'
                     '他のポケカ13BOX・ワンピBOX12種・HEROINES PRECIOUS 11,500・PSA10 19枚は据え置き。')
    if s['id'] == 'kaikyo':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/12 12:20のWeb組監視で再び変更を検知し、更新日:2026年12月12日の表を全31商品・2ページ再取得'
                     '（1ページ目20件は実HTML、2ページ目11件はブラウザでページャー2）。掲載5BOX（ハドウシーカー6,000・'
                     '30th CELEBRATION 15,000・ストームエメラルダ6,000・MEGAドリームex 9,500・151 40,500）は据え置きで、'
                     '変動はBOX枠のない30th CELEBRATION カードセット9種セット12,300→12,500のみ。'
                     'エーフィ・ブラッキー9,000・FUTURISTIC BOX 40,000、2ページ目11件も変動なし。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
