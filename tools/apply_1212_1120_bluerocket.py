# -*- coding: utf-8 -*-
"""2026-12-12 11:20枠: ブルロケ（Blue Rocket 秋葉原昭和通り店）の変更を実ページで取り直して反映。

取得（2026-12-12 11:19〜11:21 JST）:
  ブルロケ https://bluerocket-tcg.com/products?page=1..10
           10ページ・ユニーク182商品（各ページ40行＝PC/モバイルの二重マークアップをIDでdedupe）
           data-product-price＝買取金額（税込）
  変動7件は /products/{id} の「買取価格（税込）」¥表示でも一致確認
"""
import datetime
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work/br')
TODAY = '2026-12-12'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
HHMM = now.strftime('%H:%M')

U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/12 %s再取得・一覧10ページ182商品／'
           '買取金額（税込）で掲載38SKUを照合）' % HHMM)

# 収録SKUの商品名（公式一覧の表記そのまま） -> (boxId, cond)
NAME2SKU = {
    '【BOX】30th CELEBRATION': ('30th', 'sealed'),
    '【シュリンク無しBOX】30th CELEBRATION': ('30th', 'opened'),
    '【BOX】ストームエメラルダ': ('stormemerald', 'sealed'),
    '【シュリンク無しBOX】ストームエメラルダ': ('stormemerald', 'opened'),
    '【BOX】アビスアイ': ('abysseye', 'sealed'),
    '【シュリンク無しBOX】アビスアイ': ('abysseye', 'opened'),
    '【BOX】ムニキスゼロ': ('munikis', 'sealed'),
    '【シュリンク無しBOX】ムニキスゼロ': ('munikis', 'opened'),
    '【BOX】メガドリームex': ('megadream', 'sealed'),
    '【シュリンク無しBOX】メガドリームex': ('megadream', 'opened'),
    '【BOX】メガブレイブ': ('megabrave', 'sealed'),
    '【シュリンク無しBOX】メガブレイブ': ('megabrave', 'opened'),
    '【BOX】メガシンフォニア': ('megasymphonia', 'sealed'),
    '【シュリンク無しBOX】メガシンフォニア': ('megasymphonia', 'opened'),
    '【BOX】ブラックボルト': ('blackbolt', 'sealed'),
    '【シュリンク無しBOX】ブラックボルト': ('blackbolt', 'opened'),
    '【BOX】ホワイトフレア': ('whiteflare', 'sealed'),
    '【シュリンク無しBOX】ホワイトフレア': ('whiteflare', 'opened'),
    '【BOX】ロケット団の栄光': ('rocket', 'sealed'),
    '【シュリンク無しBOX】ロケット団の栄光': ('rocket', 'opened'),
    '【BOX】熱風のアリーナ': ('heatwave', 'sealed'),
    '【シュリンク無しBOX】熱風のアリーナ': ('heatwave', 'opened'),
    '【BOX】テラスタルフェスex': ('terastal', 'sealed'),
    '【シュリンク無しBOX】テラスタルフェスex': ('terastal', 'opened'),
    '【BOX】超電ブレイカー': ('supervolt', 'sealed'),
    '【シュリンク無しBOX】超電ブレイカー': ('supervolt', 'opened'),
    '【BOX】楽園ドラゴーナ': ('paradise', 'sealed'),
    '【シュリンク無しBOX】楽園ドラゴーナ': ('paradise', 'opened'),
    '【BOX】ポケモンカード151': ('f151', 'sealed'),
    '【シュリンク無しBOX】ポケモンカード151': ('f151', 'opened'),
    '【BOX】EB-04 EGGHEAD CRISIS': ('eb04', 'sealed'),
    '【BOX】EB-03 Heroines Edition': ('eb03', 'sealed'),
    '【BOX】PRB-02 ONE PIECE CARD THE BEST vol.2': ('prb02', 'sealed'),
    '【BOX】EB-02 Anime 25th collection': ('eb02', 'sealed'),
    '【BOX】PRB-01 ONE PIECE CARD THE BEST': ('prb01', 'sealed'),
    '【BOX】EB-01 メモリアルコレクション': ('eb01', 'sealed'),
    '【BOX】OP-05 新時代の主役': ('op05', 'sealed'),
    '【BOX】OP-01 ロマンスドーン': ('op01', 'sealed'),
}

# 公式一覧を読む
seen = {}
for i in range(1, 11):
    h = (WORK / f'p{i}.html').read_text(encoding='utf-8', errors='replace')
    ids = re.findall(r'data-product-id="([^"]+)"', h)
    names = re.findall(r'data-product-name="([^"]*)"', h)
    prices = re.findall(r'data-product-price="([^"]*)"', h)
    cats = re.findall(r'data-product-category="([^"]*)"', h)
    if not (len(ids) == len(names) == len(prices) == len(cats)):
        raise SystemExit(f'page {i}: attribute counts differ')
    for pid, nm, pr, cat in zip(ids, names, prices, cats):
        nm = nm.strip()
        val = (int(pr), cat, pid)
        if pid in seen and seen[pid] != val:
            raise SystemExit(f'page {i}: conflicting duplicate {pid}')
        seen[pid] = val
print('listing products', len(seen))

# name -> price（一覧の表記で一意か確認）
by_name = {}
for i in range(1, 11):
    h = (WORK / f'p{i}.html').read_text(encoding='utf-8', errors='replace')
    for nm, pr in zip(re.findall(r'data-product-name="([^"]*)"', h),
                      re.findall(r'data-product-price="([^"]*)"', h)):
        nm = nm.strip()
        by_name.setdefault(nm, set()).add(int(pr))
for nm, vals in by_name.items():
    if len(vals) != 1:
        raise SystemExit(f'ambiguous price for {nm}: {vals}')
price_by_name = {nm: next(iter(v)) for nm, v in by_name.items()}

missing = [nm for nm in NAME2SKU if nm not in price_by_name]
if missing:
    raise SystemExit('missing from listing: ' + '; '.join(missing))

# 一覧に載っている収録SKUすべてと data.json を突合
changes = []
matched = 0
for nm, (bid, cond) in NAME2SKU.items():
    box = next((b for b in d['boxes'] if b['id'] == bid), None)
    if box is None:
        raise SystemExit(f'box missing: {bid}')
    cur = next((o for o in box['offers'] if o['storeId'] == 'bluerocket'
                and (o.get('cond') or 'sealed') == cond), None)
    if cur is None:
        raise SystemExit(f'offer missing: {bid} {cond}')
    matched += 1
    new = price_by_name[nm]
    if cur['price'] != new:
        changes.append([bid, box['name'], cond, cur['price'], new, nm])
    cur['price'] = new
    cur['asOf'] = TODAY
    cur['source'] = 'actual'
    cur['sourceUrl'] = U_BR
    cur['note'] = NOTE_BR
print('matched offers', matched)
print('=== changes ===')
for c in changes:
    print(c)
print('total changes', len(changes))


def ranks(doc, bid, cond):
    """競技順位（同額は同順位・タイ表記用に同額店舗数も返す）。"""
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    prices = [o['price'] for o in offs]
    out = {}
    for o in offs:
        best = out.get(o['storeId'])
        r = (1 + sum(1 for p in prices if p > o['price']), o['price'], len(offs),
             sum(1 for p in prices if p == o['price']))
        if best is None or r[1] > best[1]:
            out[o['storeId']] = r
        elif r[1] == best[1]:
            out[o['storeId']] = r
    return out


store_names = {s['id']: s['short'] for s in d['stores']}
print('\n=== rank moves ===')
rank_lines = []
for bid, name, cond, old, new, nm in changes:
    ob = ranks(before, bid, cond).get('bluerocket')
    nb = ranks(d, bid, cond).get('bluerocket')
    item = next(b for b in d['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    top = [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:4]]
    print(f'{name} [{cond}] {old}->{new} rank {ob} -> {nb} top {top}')
    rank_lines.append((name, cond, old, new, ob, nb))

def fmt(r):
    return f'{r[0]}位' + ('タイ' if r[3] > 1 else '') + f'/{r[2]}'


def jp(c):
    return 'シュリンク有' if c == 'sealed' else 'シュリンク無'


if not changes:
    print('no price changes')

else:
    parts = []
    for name, cond, old, new, ob, nb in rank_lines:
        arrow = '→'
        parts.append(f'{name} {jp(cond)} {old:,}{arrow}{new:,}円（{fmt(ob)}→{fmt(nb)}）')
    body = (
        f'{HHMM}のWeb組10分監視でブルロケの変更を検知し、公式 /products を1〜10ページ取り直しました'
        f'（11:19〜11:21・ユニーク182商品。「買取金額（税込）」の data-product-price を全件読み、'
        f'掲載38SKUを1件ずつ突合）。動いたのは{len(changes)}件で、'
        + '、'.join(parts) +
        f'です。変動{len(changes)}件は各商品ページ（/products/{{id}}）の「買取価格（税込）」¥表示でも一致を確認しました。'
        f'他の{38 - len(changes)}SKUは据え置き。'
        'なお30th CELEBRATIONのシュリンク無しは買取ひよこの17,200円と同額で1位タイ、'
        'メガブレイブのシュリンク有は8,000円でシンソク7,900円を抜いて単独1位になりました。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
    )
    NOTICE = {
        'id': 'notice-1212-%s-bluerocket' % now.strftime('%H%M'),
        'date': '12/12 ' + HHMM,
        'shop': 'ブルロケ',
        'storeId': 'bluerocket',
        'game': '',
        'title': ('ブルロケ 12/12 %s：30th CELEBRATION シュリンク無17,000→17,200円（3位→1位タイ）、'
                  'メガブレイブ有7,800→8,000円（2位タイ→単独1位）、メガシンフォニア無6,200→6,000円（単独1位→1位タイ）'
                  'など7件変動' % HHMM),
        'body': body,
    }
    for n_list in (d['meta']['notices'], d['notices']):
        if not any(n.get('id') == NOTICE['id'] for n in n_list):
            n_list.insert(0, NOTICE)

    d['meta']['sources'].insert(0, (
        'ブルロケ秋葉原 公式商品ページ 2026-12-12 %s JST（/products 1〜10ページ・ユニーク182商品の'
        '「買取金額（税込）」を全件読み、掲載38SKUを照合。7件変動＝30th 無17,200・ムニキスゼロ有7,300・'
        'メガドリームex有11,000・メガブレイブ有8,000・メガシンフォニア無6,000・ホワイトフレア有18,500・'
        'テラスタルフェスex有15,100。7件とも /products/{id} の「買取価格（税込）」表示と一致確認／'
        'https://bluerocket-tcg.com/products' % HHMM))

for s in (d['stores'] if changes else []):
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s.get('note', '').rstrip() + (
            ' 12/12 %s再取得（182商品・掲載38SKU）。%d件変動＝'
            % (HHMM, len(changes))
            + '、'.join(f'{name} {jp(cond)} {old:,}→{new:,}（{fmt(ob)}→{fmt(nb)}）'
                       for name, cond, old, new, ob, nb in rank_lines)
            + '。')

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
