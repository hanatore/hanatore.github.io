# -*- coding: utf-8 -*-
"""2026-12-13 11:10枠: ブルロケ（Blue Rocket 秋葉原昭和通り店）の変更を実ページで取り直して反映。

取得（2026-12-13 11:13〜11:15 JST）:
  https://bluerocket-tcg.com/products?page=1..16
  1〜9ページ各40タグ（PC/モバイルの二重マークアップを data-product-id でdedupe）、10ページ10タグ、
  11ページ目以降0件 → ユニーク185商品。data-product-price＝買取金額（税込）。
  変動4件は個別ページ（/products/1275・71・70・110）の自分の data-product-id 行の
  data-product-price でも一致確認。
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

WORK = pathlib.Path('/workspace/tmp_br_1213c')
TODAY = '2026-12-13'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
HHMM = now.strftime('%H:%M')

U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/13 %s再取得・一覧10ページ185商品／'
           '買取金額（税込）で掲載38SKUを照合）' % HHMM)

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

seen = {}
for i in range(1, 11):
    h = (WORK / f'p{i}.html').read_text(encoding='utf-8', errors='replace')
    rec = re.findall(
        r'data-product-id="([^"]+)"[^>]*?data-product-name="([^"]*)"[^>]*?'
        r'data-product-price="([^"]*)"[^>]*?data-product-category="([^"]*)"', h)
    for pid, nm, pr, cat in rec:
        nm = nm.strip()
        val = (int(pr), cat, nm)
        if pid in seen and seen[pid] != val:
            raise SystemExit(f'page {i}: conflicting duplicate {pid}: {seen[pid]} vs {val}')
        seen[pid] = val
print('listing unique products', len(seen))

by_name = {}
for pid, (pr, cat, nm) in seen.items():
    by_name.setdefault(nm, set()).add(pr)
for nm, vals in by_name.items():
    if len(vals) != 1:
        raise SystemExit(f'ambiguous price for {nm}: {vals}')
price_by_name = {nm: next(iter(v)) for nm, v in by_name.items()}

missing = [nm for nm in NAME2SKU if nm not in price_by_name]
if missing:
    raise SystemExit('missing from listing: ' + '; '.join(missing))

# 個別ページでの一致確認（変動4件・自分の data-product-id 行で読む）
INDIVIDUAL = {
    '1275': 16000,  # 【シュリンク無しBOX】30th CELEBRATION
    '71': 15100,    # 【BOX】テラスタルフェスex
    '70': 21800,    # 【BOX】超電ブレイカー
    '110': 20800,   # 【シュリンク無しBOX】超電ブレイカー
}
for pid, expect in INDIVIDUAL.items():
    h = (WORK / f'd{pid}.html').read_text(encoding='utf-8', errors='replace')
    rec = re.findall(r'data-product-id="' + pid +
                     r'" data-product-name="([^"]*)" data-product-price="([0-9]+)"', h)
    got = {int(x) for _, x in rec}
    if got != {expect}:
        raise SystemExit(f'individual page /products/{pid}: expected {expect}, got {sorted(got)}')
print('individual pages verified', len(INDIVIDUAL))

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
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    prices = [o['price'] for o in offs]
    out = {}
    for o in offs:
        out[o['storeId']] = (1 + sum(1 for p in prices if p > o['price']), o['price'],
                             len(offs), sum(1 for p in prices if p == o['price']))
    return out


def fmt(r):
    return f'{r[0]}位' + ('タイ' if r[3] > 1 else '') + f'/{r[2]}'


def jp(c):
    return 'シュリンク有' if c == 'sealed' else 'シュリンク無'


store_names = {s['id']: s['short'] for s in d['stores']}
print('\n=== rank moves ===')
rank_lines = []
for bid, name, cond, old, new, nm in changes:
    ob = ranks(before, bid, cond).get('bluerocket')
    nb = ranks(d, bid, cond).get('bluerocket')
    item = next(b for b in d['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    top = [(store_names.get(o['storeId'], o['storeId']), o['price']) for o in offs[:5]]
    print(f'{name} [{cond}] {old}->{new} rank {ob} -> {nb} top {top}')
    rank_lines.append((name, cond, old, new, ob, nb))

if changes:
    pairs = {}
    for nm, (bid, cond) in NAME2SKU.items():
        pairs.setdefault(bid, {})[cond] = price_by_name[nm]
    changed_ids = {c[0] for c in changes}
    pairs = {k: v for k, v in pairs.items() if k not in changed_ids}
    unchanged = []
    for bid, v in pairs.items():
        box = next(b for b in d['boxes'] if b['id'] == bid)
        if 'sealed' in v and 'opened' in v:
            unchanged.append(f'{box["name"]} {v["sealed"]:,}/{v["opened"]:,}')
        else:
            unchanged.append(f'{box["name"]} {list(v.values())[0]:,}')
    parts = [f'{name} {jp(cond)} {old:,}→{new:,}円（{fmt(ob)}→{fmt(nb)}）'
             for name, cond, old, new, ob, nb in rank_lines]
    body = (
        f'{HHMM}のWeb組10分監視（11:09検知）でブルロケの変更を検知し、公式 /products を1〜10ページ取り直しました'
        f'（11:13〜11:15取得・ユニーク185商品。「買取金額（税込）」の data-product-price を全件読み、'
        f'掲載38SKUを1件ずつ突合）。動いたのは{len(changes)}件で、'
        + '、'.join(parts) +
        'です。いずれも値下がりで、変動した4商品は個別ページ（/products/1275・71・70・110）の'
        '自分の商品欄の data-product-price でも同じ金額を確認しました。'
        f'他の{38 - len(changes)}SKU（' + '・'.join(unchanged) + '）は据え置きです。'
        'なお掲載185商品のうち未収録側では、MEGAプレミアムトレーナーBOX 8,400→8,000円・'
        'OP-10 王族の血統 11,500→11,000円が値下がり、オルタージェネシス 59,000→59,500円・'
        '摩天パーフェクト 17,500→17,800円・VSTARユニバース 24,200→24,500円・黒炎の支配者 14,600→14,700円・'
        'バイオレットex 9,000→9,100円・スペシャルBOX ヒロシマ 9,500→9,700円・フクオカ 9,200→9,300円が値上がり、'
        'スペースジャグラー 13,000→12,500円が値下がりしています（いずれもハナトレ未収録BOX・セットのため加えていません）。'
        '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
    )
    NOTICE = {
        'id': 'notice-1213-%s-bluerocket' % now.strftime('%H%M'),
        'date': '12/13 ' + HHMM,
        'shop': 'ブルロケ',
        'storeId': 'bluerocket',
        'game': '',
        'title': ('ブルロケ 12/13 %s：4件値下がり（30th CELEBRATION シュリンク無 16,500→16,000円、'
                  '超電ブレイカー 有22,000→21,800円・無21,000→20,800円、テラスタルフェスex 有15,200→15,100円）' % HHMM),
        'body': body,
    }
    for n_list in (d['meta']['notices'], d['notices']):
        if not any(n.get('id') == NOTICE['id'] for n in n_list):
            n_list.insert(0, NOTICE)

    d['meta']['sources'].insert(0, (
        'ブルロケ秋葉原 公式商品ページ 2026-12-13 %s JST（/products 1〜10ページ・ユニーク185商品の'
        '「買取金額（税込）」を全件読み、掲載38SKUを照合。変動4件＝30th 無16,500→16,000、'
        'テラスタルフェスex有15,200→15,100、超電ブレイカー有22,000→21,800・無21,000→20,800。'
        '個別ページ /products/1275・71・70・110 の自商品欄 data-product-price と一致確認／'
        'https://bluerocket-tcg.com/products' % HHMM))

    for s in d['stores']:
        if s['id'] == 'bluerocket':
            s['lastChecked'] = TODAY
            s['note'] = s.get('note', '').rstrip() + (
                ' 12/13 %s再取得（185商品・掲載38SKU）。%d件値下がり＝'
                % (HHMM, len(changes))
                + '、'.join(f'{name} {jp(cond)} {old:,}→{new:,}（{fmt(ob)}→{fmt(nb)}）'
                           for name, cond, old, new, ob, nb in rank_lines)
                + '。他34SKUは10:51時点から据え置き。')

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
print(body)
