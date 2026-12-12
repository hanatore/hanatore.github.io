# -*- coding: utf-8 -*-
"""2026-12-13 04:10枠: Web組10分監視（04:09検知）のシンソク・ブルロケを実ページで取り直して反映。

取得（2026-12-13 04:10〜04:17 JST）:
  シンソク   /api/items 全88ページ・3,491件（BOX260・PSA961・UNOPENED_OTHER 143 ほか）を全件取得。
             実ページ /yuso-kaitori（ポケカ40カード）・/yuso-kaitori/onepiece（ワンピ40商品）の
             yk-card__price と全件一致。変動分のポケカBOX5件・PSA10 11枚は
             /yuso-kaitori/items/{id} の「状態SでX円（2026年12月13日時点）」で個別確認
             （ワンピBOX4件は一覧ページのみ＝ワンピは個別ページを持たない）。
             BOX9件（ハドウ6,500・30th 19,000・ストームエメラルダ6,700・インフェルノX 14,500・
             超電ブレイカー22,000・OP-18 5,500・EB-05 7,600・OP-16 7,100・PRB-01 17,700）と
             PSA10 11枚が変動。ロイヤルマスク085/SM-PはPSA10の掲載が無く前回値保持。
  ブルロケ   https://bluerocket-tcg.com/products?page=1..11 （1〜9ページ各40・10ページ6タグ、11ページ0件。
             data-product-id でdedupeしてユニーク183商品）。変動3件は
             /products/1275・/1209・/125 の data-product-price でも一致確認。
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

WORK = pathlib.Path('/workspace/work/1213-0410')
TODAY = '2026-12-13'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
FRAME = '04:10'

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
U_BR = 'https://bluerocket-tcg.com/products'
NOTE_SK = ('シンソク 12/13 %s 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX18種・ワンピBOX12種・HEROINES PRECIOUS・PSA10 19枚を全件照合）' % FRAME)
NOTE_SK_PSA = ('シンソク 12/13 %s PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
               '（型番 {model}）' % FRAME)
NOTE_BR = ('ブルロケ秋葉原 公式商品ページ（12/13 %s再取得・一覧10ページ183商品／'
           '買取金額（税込）で掲載38SKUを照合）' % FRAME)


def maps_from(path, names):
    tree = ast.parse(pathlib.Path(path).read_text(encoding='utf-8'))
    return {n.targets[0].id: ast.literal_eval(n.value)
            for n in tree.body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in names}


_m = maps_from(BASE / 'tools' / 'apply_1210_1100_shinsoku.py', ('BOXMAP', 'PSAMAP'))
BOXMAP, PSAMAP = _m['BOXMAP'], _m['PSAMAP']
NAME2SKU = maps_from(BASE / 'tools' / 'apply_1212_1550_bluerocket.py', ('NAME2SKU',))['NAME2SKU']

API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))
box_items = {}
for it in API:
    if it['type'] in ('BOX', 'UNOPENED_OTHER', 'DECK', 'PACK'):
        box_items.setdefault(it['name'], []).append(it)
psa_items = [i for i in API if i['type'] == 'PSA']
br_raw = json.loads((WORK / 'br_prices.json').read_text(encoding='utf-8'))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
br_prices = {norm(k): int(v) for k, v in br_raw.items()}

changes = []   # [店, 種別, id, 表示名, cond, 旧, 新, 型番]
held = []

# ============ シンソク BOX ============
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
            changes.append(['シンソク', 'box', b['id'], b['name'],
                            o.get('cond') or 'sealed', o['price'], new, None])
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_SK

# ============ シンソク PSA10 ============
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
        if len(cand) != 1:
            # ロイヤルマスク085/SM-PはPSA10が一覧に無い（PSA9のみ）ため前回の確認値を保持
            if len(cand) == 0 and c['id'] == 'psa-sk-royalmask-085':
                held.append(c['id'])
                continue
            raise SystemExit('psa match %s %s %s: %d' % (c['id'], model, nm, len(cand)))
        new = int(cand[0]['postal_purchase_price_s'])
        if o['price'] != new:
            changes.append(['シンソク', 'psa', c['id'], c['name'] + ' ' + c['code'],
                            'psa10', o['price'], new, model])
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_SK_PSA.format(model=model)

# ============ ブルロケ ============
for nm, (bid, cond) in NAME2SKU.items():
    box = next(b for b in d['boxes'] if b['id'] == bid)
    o = next(o for o in box['offers']
             if o['storeId'] == 'bluerocket' and (o.get('cond') or 'sealed') == cond)
    new = br_prices[norm(nm)]
    if o['price'] != new:
        changes.append(['ブルロケ', 'box', bid, box['name'], cond, o['price'], new, None])
    o['price'] = new
    o['asOf'] = TODAY
    o['source'] = 'actual'
    o['sourceUrl'] = U_BR
    o['note'] = NOTE_BR

print('=== changes (%d) ===' % len(changes))
for c in changes:
    print(c)
assert len(changes) == 23, 'expected 23 changes - abort (got %d)' % len(changes)
assert held == ['psa-sk-royalmask-085'], held


def jp(cond):
    return {'sealed': 'シュリンク有', 'opened': 'シュリンク無', 'psa10': 'PSA10'}[cond]


sn = {s['id']: s['short'] for s in d['stores']}
STORE_LABEL = {'shinsoku': 'シンソク', 'bluerocket': 'ブルロケ秋葉原'}


def rank(doc, kind, ident, cond, sid):
    if kind == 'box':
        item = next(b for b in doc['boxes'] if b['id'] == ident)
        offs = [o for o in item['offers'] if o['type'] == 'buy'
                and (o.get('cond') or 'sealed') == cond]
    else:
        item = next(x for x in doc['psaCards'] if x['id'] == ident)
        offs = [o for o in item['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    mine = next(o for o in offs if o['storeId'] == sid)
    pos = 1 + sum(1 for o in offs if o['price'] > mine['price'])
    ties = sum(1 for o in offs if o['price'] == mine['price'])
    return pos, len(offs), ties, [(sn[o['storeId']], o['price']) for o in offs]


def fmt_rank(r):
    return '%d位%s/%d店' % (r[0], 'タイ' if r[2] > 1 else '', r[1])


sid_of = {'シンソク': 'shinsoku', 'ブルロケ': 'bluerocket'}
print('\n=== rank moves ===')
rows = []
for store, kind, ident, name, cond, old, new, model in changes:
    ro = rank(before, kind, ident, cond, sid_of[store])
    rn = rank(d, kind, ident, cond, sid_of[store])
    print('%s | %s | %s %s | %s -> %s | %s -> %s' % (
        store, name, jp(cond), model or '', f'{old:,}', f'{new:,}', fmt_rank(ro), fmt_rank(rn)))
    print('     top:', rn[3][:6])
    rows.append((store, kind, ident, name, cond, model, old, new, ro, rn))

json.dump([[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7],
            list(r[8][:3]), r[8][3], list(r[9][:3]), r[9][3]] for r in rows],
          open(WORK / 'diag.json', 'w'), ensure_ascii=False, indent=1)

# ============ 据え置きの洗い出し ============
changed_box = {(r[0], r[2]) for r in rows if r[1] == 'box'}
changed_psa = {r[2] for r in rows if r[1] == 'psa'}
sk_still = [(b['name'], o['price']) for b in d['boxes'] for o in b['offers']
            if o['storeId'] == 'shinsoku' and ('シンソク', b['id']) not in changed_box]
sk_still_psa = [(c['name'] + ' ' + c['code'], o['price']) for c in d['psaCards']
                for o in c['offers']
                if o.get('storeId') == 'shinsoku' and c['id'] not in changed_psa
                and c['id'] not in held]
br_still = [n for n, (bid, cond) in NAME2SKU.items()
            if ('ブルロケ', bid) not in changed_box]
print('\nstill: shinsokuBOX', len(sk_still), 'shinsokuPSA', len(sk_still_psa), 'br', len(br_still))
print(sk_still)
print(sk_still_psa)

# ============ お知らせ ============
TITLE = ('シンソク・ブルロケ 12/13 04:10：23件値動き（シンソク ポケカBOX9件＝30th CELEBRATION '
         '18,800→19,000円で単独2位・インフェルノX 14,500円・超電ブレイカー22,000円、PSA10 11枚。'
         'ブルロケ 30th無17,000円・ストームエメラルダ有6,800円・アビスアイ無6,400円）')
BODY = (
    '04:09のWeb組10分監視で、シンソクとブルロケの2店に同時に変更を検知しました。'
    'シンソクは公式 /api/items を全88ページ・3,491件（BOX260・PSA961・UNOPENED_OTHER 143ほか）'
    'ページ送りで全件取得し（04:10〜04:14）、実ページ /yuso-kaitori のポケカ40カードと '
    '/yuso-kaitori/onepiece のワンピ40商品の¥表示と突合しました。収録31BOX（ポケカ18・ワンピ12・'
    'HEROINES PRECIOUS）とPSA10 19枚のうち、BOX9件・PSA10 11枚が動いています。'
    '値上がりはポケカBOX2件＝30th CELEBRATION（M6a）18,800→19,000円（2位タイ→単独2位／22店中、'
    '1位買取ひよこ19,400円、3位にブルロケ秋葉原・買取番長18,800円）・'
    'インフェルノX（M2）14,300→14,500円（5位→3位タイ／16店中、フルアヘッド・トレカラウンジ別館と同額、'
    '1位らいおん15,000円・2位買取ひよこ14,800円）。'
    '値下がりは7件＝ハドウシーカー（M7）6,600→6,500円（3位タイ→7位タイ／18店中、ホムラ名古屋・'
    'TCG DELTAと同額、1位買取番長6,800円）／ストームエメラルダ（M6）7,000→6,700円（3位タイ→6位タイ／'
    '20店中、ホムラ秋葉原と同額）／超電ブレイカー（SV8）23,000→22,000円（11位タイ→13位タイ／18店中、'
    '買取サムライ・ブルロケ秋葉原と同額）／OP-18 神の支配 5,800→5,500円（10位タイ→11位タイ／14店中、'
    'アムタフ大須と同額、1位買取番長7,000円）／EB-05 8,100→7,600円（2位タイ→5位タイ／13店中、'
    'トレカリミテッドと同額、1位EXPO大須8,200円）／OP-16 決戦の刻 7,200→7,100円（4位タイ→7位／14店中）／'
    'PRB-01 17,800→17,700円（6位のまま／15店中）です。'
    'PSA10は11枚動き、値上がり9枚＝リーリエ#119（119/114）2,150,000→2,210,000円（4位→2位／7店中、'
    '1位Vault名古屋2,300,000円）・アセロラ#056（056/049）1,390,000→1,410,000円（6位→5位）・'
    'ルザミーネ#120（120/114）369,000→382,000円（5位→4位）・リーリエ#066（066/060）1,040,000→'
    '1,060,000円（8位→7位）・スイレン#118（118/114）193,000→198,000円（3位のまま）・'
    'ルザミーネ#055（055/050）237,000→239,000円（4位のまま）・エリカのおもてなし#190（190/173）'
    '157,000→158,000円（6位のまま）・アローラの仲間たち#401（401/SM-P）461,000→462,000円・'
    'マオ#055（055/050）127,000→128,000円。値下がり2枚＝アセロラ#395（395/SM-P）2,750,000→'
    '2,700,000円（3位→3位タイ／5店中、KoDuckYa大須・NJY大須と同額）・ルチア#104（104/096）'
    '214,000→207,000円（6位のまま）です。'
    'ブルロケは公式 /products を1〜11ページ取り直し（04:15〜04:17・data-product-idでdedupeして'
    'ユニーク183商品。「買取金額（税込）」の data-product-price を全件読み、掲載38SKUを1件ずつ突合）、'
    '3件が値下がりしました。30th CELEBRATION シュリンク無 17,200→17,000円（3位→4位／12店中、'
    '1位買取ひよこ17,600円・2位買取番長17,400円・3位EXPO大須17,100円）／ストームエメラルダ '
    'シュリンク有 7,000→6,800円（3位タイのまま／20店中、ラントゥ・買取番長と同額、1位買取ひよこ7,200円）／'
    'アビスアイ シュリンク無 6,600→6,400円（1位のまま／12店中、2位買取ひよこ6,300円）です。'
    'ブルロケは商品数が182→183に増えていますが、増えた1商品はハナトレ未収録のため追加していません。'
    '据え置きはシンソクBOX22種（アビスアイ7,300・ムニキスゼロ7,400・メガドリームex 10,800・'
    'メガブレイブ8,000・メガシンフォニア7,400・ブラックボルト19,300・ホワイトフレア18,300・'
    'ロケット団の栄光18,200・熱風のアリーナ16,200・テラスタルフェスex 14,600・楽園ドラゴーナ14,000・'
    'ポケモンカード151 39,000・HEROINES PRECIOUS 11,500・OP-05 38,100・OP-01 28,200・OP-17 8,300・'
    'EB-04 11,800・EB-03 10,600・PRB-02 9,100・EB-02 20,100・EB-01 17,300・ニンジャスピナー6,700）、'
    'PSA10 7枚（リーリエ#397 9,100,000・ピカチュウ#279 4,450,000・マリオピカチュウ#294 4,400,000・'
    'ルイージピカチュウ#296 2,400,000・グズマ#396 270,000・かんこうきゃく#192 218,000・'
    'エリカのおもてなし#107 40,000）、ブルロケ35SKU（30th有18,800・アビスアイ有7,200・メガドリームex '
    '11,000/10,100・メガブレイブ8,000/7,300・メガシンフォニア7,300/6,000・ブラックボルト19,400/17,000・'
    '151 38,000/30,000・EB-04 12,500・EB-01 18,500・OP-05 38,000・OP-01 28,200 ほか）です。'
    'ロイヤルマスク#085（085/SM-P）のPSA10は今回も一覧に掲載が無い（PSA9 3,420,000円のみ）ため、'
    '前回確認値10,000,000円を保持しています。'
    '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内、PSA10は同型番の店舗比較）です。'
)
NOTICE = {
    'id': 'notice-1213-0410-web',
    'date': '12/13 04:10',
    'shop': 'シンソク・ブルロケ',
    'storeId': 'shinsoku',
    'game': '',
    'title': TITLE,
    'body': BODY,
}
for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-13 04:10〜04:14再取得（/api/items を全88ページ・3,491件＝'
     'BOX260・PSA961・UNOPENED_OTHER 143ほかページ送りで全件取得し、収録31BOX・PSA10 19枚を突合。'
     '収録内の変動はポケカBOX9件＝30th CELEBRATION 18,800→19,000・インフェルノX 14,300→14,500・'
     'ハドウシーカー6,600→6,500・ストームエメラルダ7,000→6,700・超電ブレイカー23,000→22,000・'
     'OP-18 5,800→5,500・EB-05 8,100→7,600・OP-16 7,200→7,100・PRB-01 17,800→17,700と、PSA10 11枚。'
     '実ページ /yuso-kaitori のポケカ40カード・/yuso-kaitori/onepiece のワンピ40商品の¥表示と全件一致し、'
     '変動のポケカBOX5件とPSA10 11枚は /yuso-kaitori/items/{id} の「状態SでX円（2026年12月13日時点）」'
     'でも一致確認。ワンピBOX4件はワンピ側に個別ページが無いため一覧ページで確認。'
     'ワンピBOXの他11種とHEROINES PRECIOUS 11,500は据え置き。PSA10は7枚据え置き＋ロイヤルマスク#085は'
     '掲載なしで前回値保持／https://shinsoku-tcg.com/yuso-kaitori'),
    ('ブルロケ秋葉原 公式商品ページ 2026-12-13 04:15〜04:17 JST（/products 1〜11ページ・'
     'data-product-idでdedupeしてユニーク183商品の「買取金額（税込）」を全件読み、掲載38SKUを照合。'
     '変動3件＝30th CELEBRATION シュリンク無17,200→17,000・ストームエメラルダ シュリンク有7,000→6,800・'
     'アビスアイ シュリンク無6,600→6,400。/products/1275・/1209・/125 の data-product-price と一致確認。'
     '新規1商品は未収録のため追加せず／https://bluerocket-tcg.com/products'),
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/13 04:10のWeb組監視で検知し、/api/items を全88ページ・3,491件（BOX260・'
                     'PSA961・UNOPENED_OTHER 143ほか）ページ送りで全件取得し、収録31BOXとPSA10 19枚を突合。'
                     'ポケカBOX9件が変動（30th CELEBRATION 18,800→19,000で単独2位/22、インフェルノX '
                     '14,300→14,500で3位タイ/16、ハドウシーカー6,600→6,500で7位タイ/18、ストームエメラルダ '
                     '7,000→6,700で6位タイ/20、超電ブレイカー23,000→22,000で13位タイ/18、OP-18 5,800→5,500、'
                     'EB-05 8,100→7,600、OP-16 7,200→7,100、PRB-01 17,800→17,700）で、PSA10は11枚変動'
                     '（リーリエ#119 2,210,000・ルザミーネ#120 382,000・アセロラ#056 1,410,000 など9枚値上がり、'
                     'アセロラ#395 2,700,000・ルチア#104 207,000 が値下がり）。ワンピBOX12種・'
                     'HEROINES PRECIOUS 11,500・PSA10 7枚は据え置き。実ページの¥表示と個別ページの'
                     '「状態SでX円（2026年12月13日時点）」で一致確認。')
    if s['id'] == 'bluerocket':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/13 04:10のWeb組監視で検知し、/products を1〜11ページ再取得（183商品・掲載38SKU）。'
                     '3件値下がり＝30th CELEBRATION シュリンク無17,200→17,000（3位→4位/12）、'
                     'ストームエメラルダ シュリンク有7,000→6,800（3位タイ/20のまま）、アビスアイ シュリンク無'
                     '6,600→6,400（1位/12のまま）。/products/1275・/1209・/125 の個別ページでも一致。'
                     '他35SKUは据え置き。')

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
