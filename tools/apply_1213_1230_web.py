# -*- coding: utf-8 -*-
"""2026-12-13 12:30枠: Web組10分監視（12:29検知）のシンソク・ブルロケを実ページで取り直して反映。

取得（2026-12-13 12:31〜12:34 JST）:
  シンソク /api/items を type 別に全件取得（BOX 178・PSA10 866・NORMAL 1825・PACK 82・
    UNOPENED_OTHER 45 ほか、重複除外でユニーク3,485件）し、収録31BOX・PSA10 19枚を突合。
    実ページ /yuso-kaitori（ポケカ40カード）・/yuso-kaitori/onepiece（ワンピ40商品）の
    yk-card__price と掲載分は全件一致。収録内の変動はゼロ。
    PSA10のリーリエ397/SM-P・ロイヤルマスク085/SM-Pは今回PSA10の掲載がなく（PSA9のみ）、
    前回値を保持。
  ブルロケ /products 1〜10ページ・ユニーク185商品（data-product-id 重複除外）。
    収録38SKUのうち1件のみ変動＝30th CELEBRATION シュリンク無し 16,000→15,000円。
    個別ページ /products/1275 の自分の商品欄 data-product-price でも15,000を確認。
"""
import ast
import datetime
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work/1213-1230')
TODAY = '2026-12-13'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
HHMM = now.strftime('%H:%M')

U_BR = 'https://bluerocket-tcg.com/products'
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/13 %s再取得・一覧10ページ185商品／'
           '買取金額（税込）で掲載38SKUを照合）' % HHMM)
U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'

# ---------------- シンソク: /api/items 全件で収録SKUを照合（変動ゼロを確認） ----------------
tree = ast.parse((BASE / 'tools' / 'apply_1210_1100_shinsoku.py').read_text(encoding='utf-8'))
_m = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
      if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in ('BOXMAP', 'PSAMAP')}
BOXMAP, PSAMAP = _m['BOXMAP'], _m['PSAMAP']

API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))
box_items = {}
for it in API:
    if it['type'] in ('BOX', 'UNOPENED_OTHER', 'DECK', 'PACK'):
        box_items.setdefault(it['name'], []).append(it)
psa_items = [i for i in API if i['type'] == 'PSA']

sk_changes = []
for b in d['boxes']:
    offs = [o for o in b['offers'] if o['storeId'] == 'shinsoku']
    if not offs:
        continue
    nm = BOXMAP[b['id']]
    cands = box_items.get(nm)
    if not cands:
        raise SystemExit('missing box: ' + nm)
    ps = {c['postal_purchase_price_s'] for c in cands}
    if len(ps) != 1 or None in ps:
        raise SystemExit('ambiguous box %s: %s' % (nm, ps))
    new = int(ps.pop())
    for o in offs:
        if o['price'] != new:
            sk_changes.append((b['id'], b['name'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY

psa_held = []
for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        model, nm, rar = PSAMAP[c['id']]
        cand = [i for i in psa_items
                if str(i.get('modelno')) == model
                and 'psa10' in [t['slug'] for t in i.get('tags') or []]]
        cand = [i for i in cand if i['name'] == nm
                and (rar is None or (i.get('rarity') or '') == rar)]
        if len(cand) == 0:
            psa_held.append((c['id'], c['name'], c['code'], model, o['price']))
            continue
        if len(cand) != 1:
            raise SystemExit('psa ambiguous %s: %d' % (c['id'], len(cand)))
        new = int(cand[0]['postal_purchase_price_s'])
        if o['price'] != new:
            sk_changes.append((c['id'], c['name'] + ' ' + c['code'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY

print('=== shinsoku changes (%d) ===' % len(sk_changes))
for c in sk_changes:
    print(c)
print('psa held (no PSA10 listing):', psa_held)
assert len(sk_changes) == 0, 'shinsoku changed - unexpected'
assert {h[0] for h in psa_held} == {'psa-sk-lillie-397', 'psa-sk-royalmask-085'}, psa_held

# ---------------- ブルロケ: /products 全ページ照合 ----------------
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
    h = (WORK / ('br_p%d.html' % i)).read_text(encoding='utf-8', errors='replace')
    rec = re.findall(
        r'data-product-id="([^"]+)"[^>]*?data-product-name="([^"]*)"[^>]*?'
        r'data-product-price="([^"]*)"[^>]*?data-product-category="([^"]*)"', h)
    for pid, nm, pr, cat in rec:
        nm = nm.strip()
        val = (int(pr), cat, nm)
        if pid in seen and seen[pid] != val:
            raise SystemExit('page %d: conflicting duplicate %s' % (i, pid))
        seen[pid] = val
print('listing unique products', len(seen))

by_name = {}
for pid, (pr, cat, nm) in seen.items():
    by_name.setdefault(nm, set()).add(pr)
for nm, vals in by_name.items():
    if len(vals) != 1:
        raise SystemExit('ambiguous price for %s: %s' % (nm, vals))
price_by_name = {nm: next(iter(v)) for nm, v in by_name.items()}

missing = [nm for nm in NAME2SKU if nm not in price_by_name]
if missing:
    raise SystemExit('missing from listing: ' + '; '.join(missing))

# 個別ページ /products/1275（30th シュリンク無し）で自分の欄を確認
h = (WORK / 'br_1275.html').read_text(encoding='utf-8', errors='replace')
rec = re.findall(r'data-product-id="1275" data-product-name="([^"]*)" data-product-price="([0-9]+)"', h)
got = {int(x) for _, x in rec}
print('/products/1275 own row', got)
if got != {15000}:
    raise SystemExit('/products/1275 expected 15000, got %s' % sorted(got))

br_changes = []
matched = 0
for nm, (bid, cond) in NAME2SKU.items():
    box = next((b for b in d['boxes'] if b['id'] == bid), None)
    if box is None:
        raise SystemExit('box missing: ' + bid)
    cur = next((o for o in box['offers'] if o['storeId'] == 'bluerocket'
                and (o.get('cond') or 'sealed') == cond), None)
    if cur is None:
        raise SystemExit('offer missing: %s %s' % (bid, cond))
    matched += 1
    new = price_by_name[nm]
    if cur['price'] != new:
        br_changes.append((bid, box['name'], cond, cur['price'], new, nm))
    cur['price'] = new
    cur['asOf'] = TODAY
    cur['source'] = 'actual'
    cur['sourceUrl'] = U_BR
    cur['note'] = NOTE_BR
print('matched offers', matched)
print('=== bluerocket changes (%d) ===' % len(br_changes))
for c in br_changes:
    print(c)
assert len(br_changes) == 1, br_changes
assert br_changes[0][0] == '30th' and br_changes[0][2] == 'opened', br_changes

# ---------------- 順位 ----------------
sn = {s['id']: s['short'] for s in d['stores']}


def rank(doc, bid, cond, sid='bluerocket'):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o['type'] == 'buy'
            and (o.get('cond') or 'sealed') == cond]
    mine = next(o for o in offs if o['storeId'] == sid)
    pos = 1 + sum(1 for o in offs if o['price'] > mine['price'])
    ties = sum(1 for o in offs if o['price'] == mine['price'])
    return pos, len(offs), ties


def fmt(r):
    return '%d位%s/%d' % (r[0], 'タイ' if r[2] > 1 else '', r[1])


bid, name, cond, old, new, _nm = br_changes[0]
ro = rank(before, bid, cond)
rn = rank(d, bid, cond)
item = next(b for b in d['boxes'] if b['id'] == bid)
offs = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
offs.sort(key=lambda o: -o['price'])
tie = [(sn[o['storeId']], o['price']) for o in offs if o['price'] == new and o['storeId'] != 'bluerocket']
above = [(sn[o['storeId']], o['price']) for o in offs if o['price'] > new]
print('%s [%s] %s -> %s | %s -> %s' % (name, cond, old, new, fmt(ro), fmt(rn)))
print('tie@new', tie)
print('above', above)

# ---------------- 据え置き一覧 ----------------
pairs = {}
for nm, (b_id, c) in NAME2SKU.items():
    pairs.setdefault(b_id, {})[c] = price_by_name[nm]
unchanged = []
for b_id, v in pairs.items():
    box = next(b for b in d['boxes'] if b['id'] == b_id)
    for c in ('sealed', 'opened'):
        if c in v and not (b_id == '30th' and c == 'opened'):
            label = '' if len(v) == 1 else ('シュリンク有 ' if c == 'sealed' else 'シュリンク無 ')
            unchanged.append('%s %s%s' % (box['name'], label, f'{v[c]:,}'))

# ---------------- お知らせ ----------------
TITLE = ('ブルロケ 12/13 %s：1件値下がり（30th CELEBRATION シュリンク無 16,000→15,000円で%s）／'
         'シンソクは収録31BOX・PSA10 19枚で変動なし' % (HHMM, fmt(rn)))
BODY = (
    '12:29のWeb組10分監視でシンソクとブルロケの2店舗に変更を検知しました。'
    'シンソクは公式 /api/items をtype別に全件取得（BOX 178・PSA10 866・NORMAL 1825・PACK 82・'
    'UNOPENED_OTHER 45 ほか、重複除外でユニーク3,485件／12:31〜12:33）し、収録31BOX（ポケカ18・'
    'ワンピ12・HEROINES PRECIOUS）とPSA10 19枚を突合しましたが、収録SKUの価格変動はゼロでした。'
    '実ページ /yuso-kaitori のポケカ40カードと /yuso-kaitori/onepiece のワンピ40商品の¥表示も'
    '全件据え置き（30th CELEBRATION 19,000・ハドウシーカー6,500・アビスアイ7,300・'
    '超電ブレイカー22,000・151 39,000・OP-17 8,100・OP-18 5,500など）です。'
    '今回の検知は未収録の新規掲載（バトルパートナーズ8,300・30th プレミアムデッキセット '
    'エーフィ・ブラッキー11,000・PSA10保証AR以上4,200）によるページ差分で、収録SKUには影響していません。'
    'PSA10は17枚が /api/items の状態S価格（かんこうきゃく#192は商品ページの「状態Sで211,000円'
    '（2026年12月13日時点）」、アセロラ#395は「2,700,000円」）と一致。'
    'リーリエ397/SM-Pとロイヤルマスク085/SM-Pは今回PSA10の掲載がなく（PSA9のみ）、前回値'
    '（9,100,000円・10,000,000円）を保持しています。'
    'ブルロケは公式 /products を1〜10ページ取り直し（12:34取得・ユニーク185商品、'
    '「買取金額（税込）」の data-product-price を全件読み、掲載38SKUを1件ずつ突合）。'
    '動いたのは1件で、30th CELEBRATION シュリンク無し 16,000→15,000円（%s→%s／12店中、'
    '1位買取ひよこ17,600円・2位買取番長17,400円・3位EXPO大須17,100円）。'
    '個別ページ /products/1275 の自分の商品欄の data-product-price でも15,000円を確認しました。'
    '%s。'
    '他の37SKU（30th CELEBRATION シュリンク有19,000・ストームエメラルダ6,700/5,800・'
    'アビスアイ7,300/6,400・ムニキスゼロ7,300/5,800・メガドリームex 11,000/10,200・'
    'メガブレイブ8,000/7,300・メガシンフォニア7,400/5,800・ブラックボルト19,400/17,000・'
    'ホワイトフレア18,500/16,000・ロケット団の栄光18,200/16,500・熱風のアリーナ16,200/15,000・'
    'テラスタルフェスex 15,100/14,100・超電ブレイカー21,800/20,800・楽園ドラゴーナ14,700/14,000・'
    'ポケモンカード151 38,000/30,000・EB-01 18,500・EB-02 20,000・EB-03 10,500・EB-04 12,500・'
    'PRB-01 17,500・PRB-02 8,500・OP-01 28,200・OP-05 38,000）は11:21時点から据え置きです。'
    '掲載は185商品で前回（11:21）と同じ商品数、追加・削除はありません。'
    '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内）です。'
)
if tie:
    BODY = BODY % (fmt(ro), fmt(rn),
                   '15,000円は' + '・'.join('%s %s円' % (s, f'{p:,}') for s, p in tie) + 'と同額')
else:
    BODY = BODY % (fmt(ro), fmt(rn), '15,000円は他店で同額なし')

NOTICE = {
    'id': 'notice-1213-%s-bluerocket' % now.strftime('%H%M'),
    'date': '12/13 ' + HHMM,
    'shop': 'ブルロケ',
    'storeId': 'bluerocket',
    'game': '',
    'title': TITLE,
    'body': BODY,
}
for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta'].setdefault('sources', [])[:0] = [
    ('ブルロケ秋葉原 公式商品ページ 2026-12-13 %s JST（/products 1〜10ページ・ユニーク185商品の'
     '「買取金額（税込）」を全件読み、掲載38SKUを照合。変動1件＝30th CELEBRATION シュリンク無し'
     '16,000→15,000。個別ページ /products/1275 の自商品欄 data-product-price と一致確認'
     '／https://bluerocket-tcg.com/products' % HHMM),
    ('シンソク 郵送買取価格一覧 2026-12-13 %s JST（/api/items を type別に全件＝BOX 178・PSA10 866・'
     'NORMAL 1825・PACK 82・UNOPENED_OTHER 45ほか、重複除外でユニーク3,485件取得し、収録31BOX・'
     'PSA10 19枚を突合。収録内の変動ゼロ。実ページ /yuso-kaitori ポケカ40カード・'
     '/yuso-kaitori/onepiece ワンピ40商品の¥表示と掲載分は全件一致。PSA10のリーリエ397/SM-P・'
     'ロイヤルマスク085/SM-PはPSA10の掲載がなく前回値保持）／https://shinsoku-tcg.com/yuso-kaitori'
     % HHMM),
]

for s in d['stores']:
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = s.get('note', '').rstrip() + (
            ' 12/13 %s再取得（185商品・掲載38SKU）。1件値下がり＝30th CELEBRATION シュリンク無 '
            '16,000→15,000（%s→%s）。他37SKUは11:21時点から据え置き。' % (HHMM, fmt(ro), fmt(rn)))
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s.get('note', '').rstrip() + (
            ' 12/13 %sのWeb組監視（12:29検知）で /api/items をtype別に全件（ユニーク3,485件）取得し、'
            '収録31BOX・PSA10 19枚を突合したが収録SKUの変動ゼロ（実ページ /yuso-kaitori・'
            '/yuso-kaitori/onepiece の¥表示も据え置き）。検知は未収録の新規掲載'
            '（バトルパートナーズ8,300・エーフィ&ブラッキー プレミアムデッキセット11,000・'
            'PSA10保証AR以上4,200）によるもの。PSA10のリーリエ397/SM-P・ロイヤルマスク085/SM-Pは'
            'PSA10の掲載がなく前回値（9,100,000・10,000,000）を保持。' % HHMM)

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', NOW)
print('notices', len(d['meta']['notices']), len(d['notices']))
print('still:', len(unchanged))
print(' / '.join(unchanged))
print('\n--- TITLE ---\n' + TITLE)
print('\n--- BODY ---\n' + BODY)
