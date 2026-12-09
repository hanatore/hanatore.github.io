# -*- coding: utf-8 -*-
"""2026-12-10 08:29枠: Web組10分監視のシンソク検知を実ページで取り直して反映。

取得（2026-12-10 08:30〜08:50 JST・curl 実HTML＋埋め込みJSON）:
  ポケカBOX  https://shinsoku-tcg.com/yuso-kaitori?type=BOX&page=1..5 （192種）
  ワンピBOX  https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （25種）
  HEROINES   https://shinsoku-tcg.com/yuso-kaitori?q=HEROINES+PRECIOUS
  PSA10      検索 q=<カード名>&type=PSA で型番＋PSA10タグが一意に一致するものだけ照合

結果:
  BOX（ポケカ30・ワンピ12・HEROINES 1）は全件据え置き（12/10 04:20と同値）。
  PSA10 19枚のうち14枚が変動（値上がり5・値下がり9）、5枚据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 08:35'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'

NOTE_BOX = 'シンソク 12/10 08:35 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）'
NOTE_PSA = 'シンソク 12/10 08:35 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'

# 12/10 08:35 時点のPSA10（カードid -> 型番, 価格）
psa = {
    'psa-sk-lillie-397': ('397/SM-P', 9000000),
    'psa-sk-royalmask-085': ('085/SM-P', 10000000),
    'psa-sk-acerola-395': ('395/SM-P', 2700000),
    'psa-sk-acerola-056': ('056/049', 1350000),
    'psa-sk-lillie-119': ('119/114', 2040000),
    'psa-sk-guzma-396': ('396/SM-P', 270000),
    'psa-sk-mallow-055': ('055/050', 126000),
    'psa-sk-lana-118': ('118/114', 194000),
    'psa-sk-erika-190': ('190/173', 160000),
    'psa-sk-erika-107': ('107/095', 38800),
    'psa-lillie-moon': ('066/060', 1050000),
    'psa-alola-friends': ('401/SM-P', 467000),
    'psa-lusamine-120': ('120/114', 368000),
    'psa-lusamine-055': ('055/050', 221000),
    'psa-lisia-104': ('104/096', 207000),
    'psa-sightseer-192': ('192/173', 213000),
    'psa-pikachu-279': ('279/XY-P', 4400000),
    'psa-mario-pikachu-294': ('294/XY-P', 4380000),
    'psa-luigi-pikachu-296': ('296/XY-P', 2390000),
}


def ranks(card):
    offs = [o for o in card['offers'] if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    out = {}
    for i, o in enumerate(offs):
        out.setdefault(o['storeId'], (i + 1, o['price']))
    return out


store_names = {s['id']: s['short'] for s in d['stores']}

old_rank = {c['id']: ranks(c) for c in d['psaCards']}
changes = []

for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if c['id'] not in psa:
            raise SystemExit(f'unmapped shinsoku psa: {c["id"]}')
        model, new = psa[c['id']]
        if o['price'] != new:
            changes.append((c['name'], c.get('code'), model, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_PSA + f'（型番 {model}）'

# BOXは全件同値。取得時刻だけ今日の照合に更新する。
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_BOX

new_rank = {c['id']: ranks(c) for c in d['psaCards']}

print('=== changes ===')
for ch in changes:
    print(ch)
print('total', len(changes))

print('\n=== rank moves (PSA10) ===')
for c in d['psaCards']:
    if not any(o.get('storeId') == 'shinsoku' for o in c['offers']):
        continue
    old = old_rank[c['id']].get('shinsoku')
    new = new_rank[c['id']].get('shinsoku')
    best = max(o['price'] for o in c['offers'] if o['type'] == 'buy')
    top = [store_names.get(o['storeId'], '?') for o in c['offers'] if o['price'] == best]
    print(f"{c['name']} {c.get('code')}: rank {old[0] if old else '?'}->{new[0] if new else '?'} "
          f"({old[1] if old else '?'}->{new[1] if new else '?'}) 1位 {'/'.join(top)} {best}")

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 08:35にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを再取得しBOXは全件据え置き、'
            'PSA10は型番＋PSA10タグで一意に照合できる19枚のうち14枚が変動'
            '（値上がり＝リーリエ119/114 2,010,000→2,040,000・リーリエ066/060 1,030,000→1,050,000・'
            'アセロラ056/049 1,340,000→1,350,000・ルザミーネ120/114 360,000→368,000・'
            'エリカのおもてなし107/095 38,600→38,800、値下がり＝マリオピカチュウ294/XY-P 4,400,000→4,380,000・'
            'ルイージピカチュウ296/XY-P 2,400,000→2,390,000・ルザミーネ055/050 229,000→221,000・'
            'ルチア104/096 216,000→207,000・かんこうきゃく192/173 215,000→213,000・'
            'エリカのおもてなし190/173 164,000→160,000・アローラの仲間たち401/SM-P 468,000→467,000・'
            'マオ055/050 128,000→126,000・スイレン118/114 195,000→194,000）。')

N = {
    'id': 'notice-1210-0835-shinsoku',
    'date': SLOT,
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'pokeca',
    'title': 'シンソク PSA10が14枚変動：リーリエ#119が2,040,000・#066が1,050,000へ、マリオピカチュウ4,380,000・ルイージ2,390,000へ。BOXは全件据え置き',
    'body': (
        '08:29のWeb組10分監視でシンソクの変更を検知し、公式の郵送買取価格を実ページで取り直しました'
        '（ポケカBOX192種を?type=BOX&page=1〜5、ワンピBOX25種、HEROINES PRECIOUS、PSA10はカード名検索で型番＋PSA10タグが一意に一致するものだけ）。'
        'BOXはポケカ30・ワンピ12・HEROINES PRECIOUSの全件が12/10 04:20と同値で据え置きでした'
        '（30th 18,300・アビスアイ7,100・メガシンフォニア7,200・メガブレイブ7,400・メガドリームex 10,800・'
        'ブラックボルト19,300・ホワイトフレア18,000・ロケット団の栄光18,200・151 39,000・OP-05 38,100・OP-01 28,200など）。'
        '変動はPSA10で、型番まで一致した19枚のうち14枚です。値上がりはリーリエ#119（119/114）2,010,000→2,040,000円、'
        'リーリエ#066（066/060）1,030,000→1,050,000円、アセロラ#056（056/049）1,340,000→1,350,000円、'
        'ルザミーネ#120（120/114）360,000→368,000円、エリカのおもてなし#107（107/095）38,600→38,800円。'
        '値下がりはマリオピカチュウ（294/XY-P）4,400,000→4,380,000円、ルイージピカチュウ（296/XY-P）2,400,000→2,390,000円、'
        'ルザミーネ#055（055/050）229,000→221,000円、ルチア#104（104/096）216,000→207,000円、'
        'かんこうきゃく#192（192/173）215,000→213,000円、エリカのおもてなし#190（190/173）164,000→160,000円、'
        'アローラの仲間たち#401（401/SM-P）468,000→467,000円、マオ#055（055/050）128,000→126,000円、'
        'スイレン#118（118/114）195,000→194,000円です。リーリエ#397 9,000,000円・ロイヤルマスク#085 10,000,000円・'
        'アセロラ#395 2,700,000円・グズマ#396 270,000円・ピカチュウ(20th)279/XY-P 4,400,000円の5枚は据え置き。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'),
}

if not any(n.get('id') == N['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, N)
if 'notices' in d and not any(n.get('id') == N['id'] for n in d['notices']):
    d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-10 08:35 JST（ポケカBOX 192件を?type=BOX&page=1〜5、ワンピBOX 25件を'
    '/yuso-kaitori/onepiece?type=BOX、HEROINES PRECIOUSを検索で取得。BOXは全件据え置き。'
    'PSA10はカード名検索（?type=PSA&q=<名前>）でカード名＋型番＋PSA10タグが一意に一致した19枚を照合し、'
    '14枚が変動＝リーリエ119/114 2,040,000・リーリエ066/060 1,050,000・アセロラ056/049 1,350,000・'
    'ルザミーネ120/114 368,000・エリカのおもてなし107/095 38,800・マリオピカチュウ294/XY-P 4,380,000・'
    'ルイージピカチュウ296/XY-P 2,390,000・ルザミーネ055/050 221,000・ルチア104/096 207,000・'
    'かんこうきゃく192/173 213,000・エリカのおもてなし190/173 160,000・アローラの仲間たち401/SM-P 467,000・'
    'マオ055/050 126,000・スイレン118/114 194,000／https://shinsoku-tcg.com/yuso-kaitori）',
]

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
