import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-07'
NOW = '2026-12-07T10:50:00+09:00'
DRY = '--apply' not in sys.argv
URL = 'https://bluerocket-tcg.com/products'
BASE_NOTE = 'ブルロケ秋葉原 公式商品ページ（12/07・{cond}）'
changes = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, price, cond, url, note):
    """ブルロケの買取オファーを更新（無ければ追加）"""
    for o in container['offers']:
        if o['storeId'] == 'bluerocket' and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), cond, o['price'], price))
            o['price'] = price
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = url
            o['note'] = note
            return True
    container['offers'].append({
        'storeId': 'bluerocket', 'type': 'buy', 'cond': cond, 'price': price,
        'asOf': TODAY, 'source': 'actual', 'sourceUrl': url, 'note': note,
    })
    added.append((container.get('name') or container.get('id'), cond, price))
    return False


# ================= Blue Rocket（ブルロケ）秋葉原 12/07 買取価格 =================
# https://bluerocket-tcg.com/products 全9ページ・162商品を取得し、data-product-name /
# data-product-price を全件照合（シュリンク有り=【BOX】／シュリンク無し=【シュリンク無しBOX】）
SEALED = 'シュリンク有'
OPENED = 'シュリンク無し'
priced = [
    # box id, シュリンク有価格, シュリンク無価格, シュリンク有URL, シュリンク無URL
    ('30th',          17700, 16000, f'{URL}/1274', f'{URL}/1275'),   # 有 17,500→17,700
    ('stormemerald',   6800,  6000, f'{URL}/1209', f'{URL}/1276'),   # 有 6,700→6,800
    ('abysseye',       6000,  5800, f'{URL}/87',   f'{URL}/125'),    # 有 新規／無 5,700→5,800
    ('munikis',        6500,  6300, f'{URL}/83',   f'{URL}/123'),    # 据え置き
    ('eb04',          12200,  None, f'{URL}/236',  None),            # 据え置き
    ('eb01',          18500,  None, f'{URL}/227',  None),            # 据え置き
]
for bid, sealed, opened, url_s, url_o in priced:
    b = box(bid)
    if sealed is not None:
        set_offer(b, sealed, 'sealed', url_s, BASE_NOTE.format(cond=SEALED))
    if opened is not None:
        set_offer(b, opened, 'opened', url_o, BASE_NOTE.format(cond=OPENED))

# ================= 店舗レコード =================
for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = ('公式サイトの商品ページに買取価格（税込）を掲載。シュリンク有無別で、'
                     '2026-12-07時点で30th CELEBRATION 17,700/16,000・ストームエメラルダ6,800/6,000・'
                     'アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-04 12,200・EB-01 18,500。'
                     '店頭は予約承認当日の持込で価格保証、郵送は当日発送で価格保証。')

# ================= 出典 =================
new_src = ('Blue Rocket（ブルロケ）秋葉原昭和通り店 公式サイト買取価格（2026-12-07 10:45取得・商品一覧9ページ全162商品を'
           'data-product-name / data-product-price で全件照合。30th 17,700/16,000・ストームエメラルダ6,800/6,000・'
           'アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-04 12,200・EB-01 18,500／'
           f'{URL}）')
srcs = d['meta']['sources']
srcs = [s for s in srcs if not (s.startswith('Blue Rocket') and '12/06時点' in s)]
srcs.insert(0, new_src)
d['meta']['sources'] = srcs

# data.json 末尾の「2026-11-27〜12-06に確認」を12-07までに更新
d['meta']['disclaimer'] = d['meta']['disclaimer'].replace('2026-11-27〜12-06に', '2026-11-27〜12-07に')

# ================= お知らせ =================
notice = {
    'id': 'notice-1207-1050-bluerocket',
    'storeId': 'bluerocket',
    'store': 'Blue Rocket（ブルロケ）秋葉原',
    'date': '12/07 10:50',
    'title': 'ブルロケ 12/07価格：30th 17,700・ストームエメラルダ6,800へ、アビスアイのシュリ有6,000が新登場',
    'body': ('公式商品一覧（全9ページ・162商品）をdata-product-name / data-product-priceで全件照合しました。'
             '30th CELEBRATION シュリンク有 17,500→17,700円、ストームエメラルダ シュリンク有 6,700→6,800円、'
             'アビスアイ シュリンク無し 5,700→5,800円に更新。アビスアイのシュリンク有 6,000円が新たに掲載されたので追加しました。'
             '30thシュリンク無し16,000・ストームエメラルダ無し6,000・ムニキスゼロ6,500/6,300・EB-04 12,200・EB-01 18,500は据え置きです。'
             '店頭買取は13:00〜19:00受付、郵送は当日発送で価格保証。'),
}
if not any(n.get('id') == notice['id'] for n in d['notices']):
    d['notices'].insert(0, notice)

d['meta']['updatedAt'] = NOW

print('changes:', len(changes))
for c in changes:
    print('  PRICE', c)
print('added:', len(added))
for a in added:
    print('  ADD', a)

if DRY:
    print('DRY RUN (pass --apply to write)')
else:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('written', P)
