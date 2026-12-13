# -*- coding: utf-8 -*-
"""2026-12-13 11:40枠: Web組10分監視（11:39検知）のシンソクを実ページで取り直して反映。

取得（2026-12-13 11:41〜11:46 JST）:
  シンソク /api/items 全89ページ・3,534件（BOX278・PSA966・UNOPENED_OTHER 145・PACK157 ほか）を全件取得。
  実ページ /yuso-kaitori（ポケカ40カード）・/yuso-kaitori/onepiece（ワンピ40商品）の yk-card__price と
  掲載分は全件一致。変動2件のうちPSA10 かんこうきゃく#192 は
  /yuso-kaitori/items/IAP2300022214 の「状態Sで211,000円（2026年12月13日時点）」で一致確認。
  ワンピBOXのOP-17は個別ページを持たない（404）ため一覧ページの¥8,100で確認。
  収録31BOX・PSA10 19枚のうち変動は2件のみ。
"""
import ast
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

WORK = pathlib.Path('/workspace/work/1213-1140')
TODAY = '2026-12-13'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
FRAME = '11:40'

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
NOTE_SK = ('シンソク 12/13 %s 郵送買取価格一覧（状態S・減額なし／'
           'ポケカBOX18種・ワンピBOX12種・HEROINES PRECIOUS・PSA10 19枚を全件照合）' % FRAME)
NOTE_SK_PSA = ('シンソク 12/13 %s PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
               '（型番 {model}）' % FRAME)


def maps_from(path, names):
    tree = ast.parse(pathlib.Path(path).read_text(encoding='utf-8'))
    return {n.targets[0].id: ast.literal_eval(n.value)
            for n in tree.body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in names}


_m = maps_from(BASE / 'tools' / 'apply_1210_1100_shinsoku.py', ('BOXMAP', 'PSAMAP'))
BOXMAP, PSAMAP = _m['BOXMAP'], _m['PSAMAP']

API = json.loads((WORK / 'api_all.json').read_text(encoding='utf-8'))
box_items = {}
for it in API:
    if it['type'] in ('BOX', 'UNOPENED_OTHER', 'DECK', 'PACK'):
        box_items.setdefault(it['name'], []).append(it)
psa_items = [i for i in API if i['type'] == 'PSA']

changes = []   # [種別, id, 表示名, cond, 旧, 新, 型番]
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
            changes.append(['box', b['id'], b['name'],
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
            if len(cand) == 0 and c['id'] == 'psa-sk-royalmask-085':
                held.append(c['id'])
                continue
            raise SystemExit('psa match %s %s %s: %d' % (c['id'], model, nm, len(cand)))
        new = int(cand[0]['postal_purchase_price_s'])
        if o['price'] != new:
            changes.append(['psa', c['id'], c['name'] + ' ' + c['code'],
                            'psa10', o['price'], new, model])
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_SK_PSA.format(model=model)

print('=== changes (%d) ===' % len(changes))
for c in changes:
    print(c)
assert len(changes) == 2, 'expected 2 changes - abort (got %d)' % len(changes)
assert held == [], held  # 085/SM-Pも今回PSA10の掲載あり（10,000,000円で据え置き確認）


def jp(cond):
    return {'sealed': 'シュリンク有', 'opened': 'シュリンク無', 'psa10': 'PSA10'}[cond]


sn = {s['id']: s['short'] for s in d['stores']}


def rank(doc, kind, ident, cond):
    if kind == 'box':
        item = next(b for b in doc['boxes'] if b['id'] == ident)
        offs = [o for o in item['offers'] if o['type'] == 'buy'
                and (o.get('cond') or 'sealed') == cond]
    else:
        item = next(x for x in doc['psaCards'] if x['id'] == ident)
        offs = [o for o in item['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    mine = next(o for o in offs if o['storeId'] == 'shinsoku')
    pos = 1 + sum(1 for o in offs if o['price'] > mine['price'])
    ties = sum(1 for o in offs if o['price'] == mine['price'])
    return pos, len(offs), ties, [(sn[o['storeId']], o['price']) for o in offs]


def fmt_rank(r):
    return '%d位%s/%d店' % (r[0], 'タイ' if r[2] > 1 else '', r[1])


rows = []
for kind, ident, name, cond, old, new, model in changes:
    ro = rank(before, kind, ident, cond)
    rn = rank(d, kind, ident, cond)
    print('%s %s %s | %s -> %s | %s -> %s' % (name, jp(cond), model or '',
                                              f'{old:,}', f'{new:,}', fmt_rank(ro), fmt_rank(rn)))
    print('   before:', ro[3])
    print('   after :', rn[3])
    rows.append((kind, ident, name, cond, model, old, new, ro, rn))

# ============ 据え置きの洗い出し ============
changed_box = {r[1] for r in rows if r[0] == 'box'}
changed_psa = {r[1] for r in rows if r[0] == 'psa'}
sk_still = [(b['name'], o['price']) for b in d['boxes'] for o in b['offers']
            if o['storeId'] == 'shinsoku' and b['id'] not in changed_box]
sk_still_psa = [(c['name'] + ' ' + c['code'], o['price']) for c in d['psaCards']
                for o in c['offers']
                if o.get('storeId') == 'shinsoku' and c['id'] not in changed_psa
                and c['id'] not in held]
print('\nstill: shinsokuBOX', len(sk_still), 'shinsokuPSA', len(sk_still_psa))
print(sk_still)
print(sk_still_psa)

# ============ お知らせ ============
TITLE = ('シンソク 12/13 11:40：2件値下がり（OP-17 世界最強の戦士 8,300→8,100円で4位/12、'
         'PSA10 かんこうきゃく#192 218,000→211,000円で8位/10）')
BODY = (
    '11:39のWeb組10分監視でシンソクに変更を検知しました。'
    '公式 /api/items を全89ページ・3,534件（BOX278・PSA966・UNOPENED_OTHER 145・PACK157 ほか）'
    'ページ送りで全件取得し（11:41〜11:46）、実ページ /yuso-kaitori のポケカ40カードと '
    '/yuso-kaitori/onepiece のワンピ40商品の¥表示と突合しました。収録31BOX（ポケカ18・ワンピ12・'
    'HEROINES PRECIOUS）とPSA10 19枚のうち、変動は2件でいずれも値下がりです。'
    'OP-17 世界最強の戦士 シュリンク有 8,300→8,100円（3位→4位／12店中、'
    '1位EXPO大須・買取サムライ8,600円、3位買取ひよこ8,200円、5位買取番長8,000円）。'
    'ワンピBOXはこの1件のみの変動で、OP-18 神の支配5,500・EB-05 7,600・OP-16 7,100・'
    'HEROINES PRECIOUS 11,500など他11種は据え置きです。'
    'PSA10はかんこうきゃく#192（192/173）218,000→211,000円（7位→8位／10店中、'
    '同額帯はトレカ海賊団大須本店214,000円の下、おたちゅう秋葉原180,000円の上）の1枚のみで、'
    'リーリエ#397 9,100,000・マリオピカチュウ#294 4,400,000・ピカチュウ#279 4,450,000など'
    '他18枚は据え置きです。'
    'ポケカBOX18種（30th CELEBRATION 19,000・ハドウシーカー6,500・アビスアイ7,300・'
    'ムニキスゼロ7,400・メガドリームex 10,800・メガブレイブ8,000・メガシンフォニア7,400・'
    '超電ブレイカー22,000・151 39,000など）も全件据え置きでした。'
    'かんこうきゃく#192は商品ページの「状態Sで211,000円（2026年12月13日時点）」、'
    'OP-17はワンピース買取一覧の¥8,100表示で一致を確認しています。'
    'ロイヤルマスク#085（085/SM-P）のPSA10は今回から一覧にPSA10の掲載があり、'
    '10,000,000円で据え置きを確認しました（PSA9は3,420,000円）。'
    '順位はハナトレに取得済みの他店価格との比較（BOXはシュリンク有無の同一条件内、PSA10は同型番の店舗比較）です。'
)
NOTICE = {
    'id': 'notice-1213-1140-shinsoku',
    'date': '12/13 11:40',
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': '',
    'title': TITLE,
    'body': BODY,
}
for n_list in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == NOTICE['id'] for n in n_list):
        n_list.insert(0, NOTICE)

d['meta'].setdefault('sources', [])[:0] = [
    ('シンソク 郵送買取価格一覧 2026-12-13 11:41〜11:46再取得（/api/items を全89ページ・3,534件＝'
     'BOX278・PSA966・UNOPENED_OTHER 145・PACK157ほかページ送りで全件取得し、収録31BOX・PSA10 19枚を突合。'
     '収録内の変動は2件＝OP-17 世界最強の戦士 8,300→8,100・PSA10 かんこうきゃく#192 218,000→211,000。'
     '実ページ /yuso-kaitori のポケカ40カード・/yuso-kaitori/onepiece のワンピ40商品の¥表示と掲載分は全件一致し、'
     'かんこうきゃく#192は /yuso-kaitori/items/IAP2300022214 の「状態Sで211,000円（2026年12月13日時点）」で一致確認。'
     'PSA10 19枚すべてを照合（ロイヤルマスク#085/SM-Pは今回PSA10の掲載があり10,000,000円で据え置き）'
     '／https://shinsoku-tcg.com/yuso-kaitori'),
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = (s.get('note', '').rstrip() +
                     ' 12/13 11:40のWeb組監視で検知し、/api/items を全89ページ・3,534件（BOX278・'
                     'PSA966・UNOPENED_OTHER 145・PACK157ほか）ページ送りで全件取得し、収録31BOXと'
                     'PSA10 19枚を突合。変動は2件の値下がり＝OP-17 世界最強の戦士 8,300→8,100（3位→4位/12）、'
                     'PSA10 かんこうきゃく#192 218,000→211,000（7位→8位/10）。ポケカBOX18種・'
                     'ワンピBOXの他11種・HEROINES PRECIOUS 11,500・PSA10 18枚は据え置き。'
                     '実ページの¥表示と、かんこうきゃく#192は商品ページの「状態Sで211,000円'
                     '（2026年12月13日時点）」で一致確認。ロイヤルマスク#085のPSA10は今回掲載があり10,000,000円で据え置き。')

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
