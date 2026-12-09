import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-07'
NOW = '2026-12-07T11:12:00+09:00'
DRY = '--apply' not in sys.argv
URL = 'https://bluerocket-tcg.com/products'
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, price, cond, url, note):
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
    raise SystemExit(f'offer not found: {container.get("id")} {cond}')


# ================= Blue Rocket（ブルロケ）秋葉原 12/07 11:10再取得 =================
# https://bluerocket-tcg.com/products 全9ページを再取得し、data-product-name /
# data-product-price を全件照合。EB-04 のシュリンク有BOXのみ 12,200→12,500、
# ほかの掲載BOX（30th 17,700/16,000・ストームエメラルダ6,800/6,000・
# アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-01 18,500）は据え置き。
NOTE = 'ブルロケ秋葉原 公式商品ページ（12/07 11:10再取得・シュリンク有）'
set_offer(box('eb04'), 12500, 'sealed', f'{URL}/236', NOTE)

# ================= 店舗レコード =================
for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = ('公式サイトの商品ページに買取価格（税込）を掲載。シュリンク有無別で、'
                     '2026-12-07時点で30th CELEBRATION 17,700/16,000・ストームエメラルダ6,800/6,000・'
                     'アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-04 12,500・EB-01 18,500。'
                     '店頭は予約承認当日の持込で価格保証、郵送は当日発送で価格保証。')

# ================= 出典 =================
new_src = ('Blue Rocket（ブルロケ）秋葉原昭和通り店 公式サイト買取価格（2026-12-07 11:10再取得・商品一覧9ページを'
           'data-product-name / data-product-price で全件照合。30th 17,700/16,000・ストームエメラルダ6,800/6,000・'
           'アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-04 12,500・EB-01 18,500／'
           f'{URL}）')
srcs = [s for s in d['meta']['sources'] if not s.startswith('Blue Rocket')]
d['meta']['sources'] = [new_src] + srcs

# ================= お知らせ =================
notice = {
    'id': 'notice-1207-1110-bluerocket',
    'storeId': 'bluerocket',
    'store': 'Blue Rocket（ブルロケ）秋葉原',
    'date': '12/07 11:10',
    'title': 'ブルロケ EB-04 EGGHEAD CRISISが12,200→12,500円に値上げ',
    'body': ('公式商品一覧（全9ページ）を再取得して全件照合しました。EB-04 EGGHEAD CRISIS シュリンク有が'
             '12,200→12,500円に値上げです。30th 17,700/16,000・ストームエメラルダ6,800/6,000・'
             'アビスアイ6,000/5,800・ムニキスゼロ6,500/6,300・EB-01 18,500は据え置きでした。'
             '店頭買取は13:00〜19:00受付、郵送は当日発送で価格保証。'),
}
if not any(n.get('id') == notice['id'] for n in d['notices']):
    d['notices'].insert(0, notice)

d['meta']['updatedAt'] = NOW

print('changes:', len(changes))
for c in changes:
    print('  PRICE', c)

if DRY:
    print('DRY RUN (pass --apply to write)')
else:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('written', P)
