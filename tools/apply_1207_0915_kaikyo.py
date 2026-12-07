import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-07'
ASOF = '2026-12-06'
NOW = '2026-12-07T09:15:00+09:00'
DRY = '--apply' not in sys.argv
URL = 'https://www.mobile-ichiban.com/Prod/3/04'
NOTE = 'モバイル一番（海峡通信）公式サイト ポケモン トレーディングカード買取表（更新日:2026年12月06日・新品/シュリンク付き未開封）'
changes = []
removed = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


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


def drop_offer(container, storeId, cond=None):
    keep = []
    hit = None
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (cond is None or (o.get('cond') or 'sealed') == cond):
            hit = o
            continue
        keep.append(o)
    if hit:
        removed.append((container.get('name') or container.get('id'), hit.get('cond'), hit.get('price')))
        container['offers'] = keep
    return hit is not None


# ================= 海峡通信（モバイル一番）12/06更新のポケカ買取表 =================
# 実ページ 2 ページ分（全33商品）を確認。シュリンク付き・新品未開封の「新品」価格のみ。
priced = [
    ('hadou', 6500),          # 6,000 -> 6,500
    ('30th', 15000),          # 据え置き
    ('megadream', 9500),      # 据え置き
    ('blackbolt', 20000),     # 23,000 -> 20,000
    ('paradise', 15000),      # 据え置き
    ('f151', 40500),          # 43,300 -> 40,500
]
for bid, price in priced:
    if not set_offer(box(bid), 'kaikyo', price, ASOF, NOTE, URL, 'sealed'):
        added.append(bid)

# 12/06時点の掲載から消え、サイト内検索でも「該当する商品はありませんでした」（＝買取カートに載らない）
for bid in ['abysseye', 'ninjaspinner', 'munikis', 'megabrave', 'megasymphonia']:
    drop_offer(box(bid), 'kaikyo', 'sealed')

# ================= 店舗レコード =================
for s in d['stores']:
    if s['id'] == 'kaikyo':
        s['lastChecked'] = ASOF
        s['note'] = ('海峡通信株式会社の買取店（社用X @kensei0224）。公式サイトのポケカ買取表が毎日更新され、'
                     '2026-12-06付の価格を確認（ポケモン トレーディングカード 全33商品・2ページ）。'
                     '最新弾はハドウシーカー6,500／30th CELEBRATION 15,000／MEGAドリームex 9,500／楽園ドラゴーナ15,000／'
                     'ブラックボルト20,000／151 40,500。アビスアイ・ニンジャスピナー・ムニキスゼロ・メガブレイブ・メガシンフォニアは'
                     '掲載がなくなりサイト内検索でも該当なし（買取表から削除）。30th関連はプレミアムデッキセット エーフィ・ブラッキー9,000・'
                     'FUTURISTIC BOX 37,000も掲載。ワンピースの買取カテゴリはサイトになし。トレカは店頭買取のみ。')

# ================= お知らせ =================
notice = {
    'id': 'notice-1207-0915-kaikyo',
    'storeId': 'kaikyo',
    'store': '海峡通信（モバイル一番）',
    'date': '12/07 09:15',
    'title': '海峡通信 12/06更新を検知：ハドウシーカー6,500へ・ブラックボルトと151は値下げ、5BOXは掲載終了',
    'body': ('公式サイト（更新日:2026年12月06日）のポケカ買取表を全2ページ・33商品ぶん確認して反映しました。'
             'ハドウシーカー 6,000→6,500円、ブラックボルト 23,000→20,000円、151 43,300→40,500円に更新。'
             '30th CELEBRATION 15,000・MEGAドリームex 9,500・楽園ドラゴーナ 15,000は据え置きです。'
             'アビスアイ・ニンジャスピナー・ムニキスゼロ・メガブレイブ・メガシンフォニアは掲載がなくなり、サイト内検索でも「該当なし」のため買取表から外しました。'),
}
if not any(n.get('id') == notice['id'] for n in d['notices']):
    d['notices'].insert(0, notice)

d['meta']['updatedAt'] = NOW

print('changes:', len(changes))
for c in changes:
    print('  PRICE', c)
print('removed:', len(removed))
for r in removed:
    print('  DROP', r)
print('added(missing):', added)

if DRY:
    print('DRY RUN (pass --apply to write)')
else:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('written', P)
