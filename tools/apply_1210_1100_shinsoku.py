# -*- coding: utf-8 -*-
"""2026-12-10 10:59枠: Web組10分監視のシンソク検知を実ページで取り直して反映。

取得（2026-12-10 11:00〜11:05 JST・公式 /api/items の実データ）:
  ポケカBOX  type=BOX&brand=ポケモン 192種（全ページ）
  ワンピBOX  type=BOX&brand=ワンピース 25種
  HEROINES   query=HEROINES PRECIOUS（ONE PIECE HEROINES PRECIOUS BOX 12,000）
  PSA10      type=PSA&brand=ポケモン 790件から型番＋PSA10タグが一意に一致する19枚

結果:
  BOX 4件が変動（EB-05 7,600→8,100 / PRB-02 8,600→9,100 / EB-03 10,500→10,600 /
  OP-18 6,500→6,400）。PSA10 19枚は全件据え置き。
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 11:00'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_SK = 'https://shinsoku-tcg.com/yuso-kaitori'
API = json.loads(pathlib.Path('/workspace/work/shinsoku-1210-11/api_all.json').read_text(encoding='utf-8'))

BOXMAP = {
    'hadou': '拡張パック「ハドウシーカー」(M7)',
    '30th': '拡張パック「30th CELEBRATION」(M6a)',
    'stormemerald': '拡張パック「ストームエメラルダ」(M6)',
    'abysseye': '拡張パック「アビスアイ」(M5)',
    'ninjaspinner': '拡張パック「ニンジャスピナー」(M4)',
    'munikis': '拡張パック「ムニキスゼロ」(M3)',
    'megadream': 'ハイクラスパック「MEGAドリームex」(M2a)',
    'infernox': '拡張パック「インフェルノX」(M2)',
    'megabrave': '拡張パック「メガブレイブ」(M1L)',
    'megasymphonia': '拡張パック「メガシンフォニア」(M1S)',
    'blackbolt': '拡張パック「ブラックボルト」(SV11B)',
    'whiteflare': '拡張パック「ホワイトフレア」(SV11W)',
    'rocket': '拡張パック「ロケット団の栄光」(SV10)',
    'heatwave': '強化拡張パック「熱風のアリーナ」(SV9a)',
    'terastal': 'ハイクラスパック「テラスタルフェスex」(SV8a)',
    'supervolt': '強化拡張パック「超電ブレイカー」(SV8)',
    'paradise': '強化拡張パック「楽園ドラゴーナ」(SV7a)',
    'f151': '強化拡張パック「ポケモンカード151」(SV2a)',
    'op18': 'OP18\u3000神の支配',
    'eb05': 'EB05 Heroines Edition Vol.2\u3000ヒロインズエディション Vol.2',
    'heroinesprecious': 'ONE PIECE HEROINES PRECIOUS BOX\u3000（未開封）',
    'op17': 'OP17 世界最強の戦士',
    'op16': 'OP16 決戦の刻',
    'eb04': 'EB04 EGGHEAD CRISIS',
    'eb03': 'EB03 Heroines edition ヒロインズエディション',
    'prb02': 'PRB02 ONE PIECE CARD THE BEST vol.2',
    'eb02': 'EB02 Anime25th collection',
    'prb01': 'PRB01 ONE PIECE CARD THE BEST',
    'eb01': 'EB01 メモリアルコレクション',
    'op05': 'OP05 新時代の主役',
    'op01': 'OP01 ROMANCE DAWN',
}
PSAMAP = {
    'psa-sk-lillie-397': ('397/SM-P', 'リーリエ(SR仕様)', 'P'),
    'psa-sk-royalmask-085': ('085/SM-P', 'ロイヤルマスク(SR仕様)', 'P'),
    'psa-sk-acerola-395': ('395/SM-P', 'アセロラ(SR仕様)', 'P'),
    'psa-sk-acerola-056': ('056/049', 'アセロラ', 'SR'),
    'psa-sk-lillie-119': ('119/114', 'リーリエ', 'SR'),
    'psa-sk-guzma-396': ('396/SM-P', 'グズマ(SR仕様)', 'P'),
    'psa-sk-mallow-055': ('055/050', 'マオ', 'SR'),
    'psa-sk-lana-118': ('118/114', 'スイレン', 'SR'),
    'psa-sk-erika-190': ('190/173', 'エリカのおもてなし', 'SR'),
    'psa-sk-erika-107': ('107/095', 'エリカのおもてなし', 'SR'),
    'psa-lillie-moon': ('066/060', 'リーリエ', 'SR'),
    'psa-alola-friends': ('401/SM-P', 'アローラの仲間たち(SR仕様)', 'P'),
    'psa-lusamine-120': ('120/114', 'ルザミーネ', 'SR'),
    'psa-lusamine-055': ('055/050', 'ルザミーネ', 'SR'),
    'psa-lisia-104': ('104/096', 'ルチア', 'SR'),
    'psa-sightseer-192': ('192/173', 'かんこうきゃく', 'SR'),
    'psa-pikachu-279': ('279/XY-P', 'ピカチュウ(20thアニバーサリー)', None),
    'psa-mario-pikachu-294': ('294/XY-P', 'マリオピカチュウ', 'P'),
    'psa-luigi-pikachu-296': ('296/XY-P', 'ルイージピカチュウ', 'P'),
}

box_items = {}
for it in API['ポケモン_BOX'] + API['ワンピース_BOX'] + API['HEROINES']:
    box_items.setdefault(it['name'], []).append(it)
psa_items = API['ポケモン_PSA']


def price_of(model_name):
    cands = box_items.get(model_name)
    if not cands:
        raise SystemExit('missing box: ' + model_name)
    prices = {c.get('postal_purchase_price_s') for c in cands}
    if len(prices) != 1:
        raise SystemExit(f'ambiguous box {model_name}: {prices}')
    p = prices.pop()
    if p is None:
        raise SystemExit('null price: ' + model_name)
    return int(p)


def psa_price_of(cid, model, nm, rarity):
    cands = [i for i in psa_items if str(i.get('modelno')) == model and 'psa10' in [t['slug'] for t in i.get('tags', [])]]
    cands = [i for i in cands if i['name'] == nm and (rarity is None or (i.get('rarity') or '') == rarity)]
    if len(cands) != 1:
        raise SystemExit(f'psa match {cid} {model} {nm}: {len(cands)} -> {[c["name"] for c in cands]}')
    return int(cands[0]['postal_purchase_price_s'])


def ranks(card_offers):
    offs = [o for o in card_offers if o['type'] == 'buy']
    offs.sort(key=lambda o: -o['price'])
    return offs


store_names = {s['id']: s['short'] for s in d['stores']}
old_rank = {}
for b in d['boxes']:
    offs = ranks(b['offers'])
    if not any(o['storeId'] == 'shinsoku' for o in offs):
        continue
    best = offs[0]['price']
    old_rank[b['id']] = {
        'rank': [i for i, o in enumerate(offs) if o['storeId'] == 'shinsoku'][0] + 1,
        'total': len(offs),
        'old': next(o['price'] for o in offs if o['storeId'] == 'shinsoku'),
        'best': best,
        'top': [store_names.get(o['storeId'], o['storeId']) for o in offs if o['price'] == best],
    }

changed = []
seen = set()
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if b['id'] in BOXMAP:
            new = price_of(BOXMAP[b['id']])
            seen.add(b['id'])
        else:
            raise SystemExit('unmapped box: ' + b['id'])
        if o['price'] != new:
            changed.append((b['id'], b['name'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = 'シンソク 12/10 11:00 郵送買取価格一覧（状態S・減額なし／ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUSを全件照合）'
missing = set(BOXMAP) - seen
if missing:
    raise SystemExit('box ids in map not in data: ' + str(missing))

psa_changed = []
seen_p = set()
NOTE_PSA = 'シンソク 12/10 11:00 PSA10買取（型番＋PSA10タグが一意に一致／減額なし・郵送可）'
for c in d['psaCards']:
    for o in c['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if c['id'] not in PSAMAP:
            raise SystemExit('unmapped psa: ' + c['id'])
        model, nm, rar = PSAMAP[c['id']]
        new = psa_price_of(c['id'], model, nm, rar)
        seen_p.add(c['id'])
        if o['price'] != new:
            psa_changed.append((c['name'], c.get('code'), model, o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_SK
        o['note'] = NOTE_PSA + f'（型番 {model}）'
missing_p = set(PSAMAP) - seen_p
if missing_p:
    raise SystemExit('psa ids in map not in data: ' + str(missing_p))

new_rank = {}
for b in d['boxes']:
    offs = ranks(b['offers'])
    if not any(o['storeId'] == 'shinsoku' for o in offs):
        continue
    best = offs[0]['price']
    new_rank[b['id']] = {
        'rank': [i for i, o in enumerate(offs) if o['storeId'] == 'shinsoku'][0] + 1,
        'total': len(offs),
        'new': next(o['price'] for o in offs if o['storeId'] == 'shinsoku'),
        'best': best,
        'top': [store_names.get(o['storeId'], o['storeId']) for o in offs if o['price'] == best],
    }

print('=== changes ===')
for ch in changed:
    r = old_rank[ch[0]]
    n = new_rank[ch[0]]
    print(f'{ch[1]}: {ch[2]} -> {ch[3]} (rank {r["rank"]}/{r["total"]} -> {n["rank"]}/{n["total"]}, 1位 {n["best"]} {" / ".join(n["top"])})')
print('total', len(changed))
print('psa changes', psa_changed)
print('\n=== all ranks ===')
for bid, r in new_rank.items():
    print(bid, f'{r["rank"]}/{r["total"]}', r['new'], '1位', r['best'], r['top'])

# お知らせ本文
def y(n):
    return f'{n:,}'

chg_desc = {
    'eb05': f'EB-05 Heroines Edition Vol.2 7,600→8,100円（4位→2位タイ・同額ネクストジェン8,100円、1位買取ひよこ8,700円）',
    'prb02': f'PRB-02 THE BEST vol.2 8,600→9,100円（6位→単独2位・1位ネクストジェン9,500円）',
    'eb03': f'EB-03 Heroines Edition 10,500→10,600円（7位タイ→6位・1位ラントゥ／トレカバンク11,000円）',
    'op18': f'OP-18 神の支配 6,500→6,400円（7位のまま・1位買取ひよこ7,300円）',
}

N = {
    'id': 'notice-1210-1100-shinsoku',
    'date': SLOT,
    'shop': 'シンソク',
    'storeId': 'shinsoku',
    'game': 'onepiece',
    'title': 'シンソク EB-05 7,600→8,100で2位タイ・PRB-02 8,600→9,100で単独2位、EB-03 10,600・OP-18 6,400（ポケカBOXとPSA10は全件据え置き）',
    'body': (
        '10:59のWeb組10分監視でシンソクの変更を検知し、公式の郵送買取価格を実データで全件取り直しました'
        '（ポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10は型番＋PSA10タグが一意に一致する19枚）。'
        '変動はワンピBOXの4件です。EB-05 Heroines Edition Vol.2が7,600→8,100円で、ネクストジェン8,100円と同額の2位タイへ'
        '（4位→2位タイ、1位買取ひよこ8,700円）。PRB-02 THE BEST vol.2が8,600→9,100円で単独2位へ'
        '（6位→2位、1位ネクストジェン9,500円）。EB-03 Heroines Editionが10,500→10,600円で6位へ'
        '（7位タイ→6位、1位ラントゥ・トレカバンク11,000円）。OP-18 神の支配は6,500→6,400円で順位は7位のまま'
        '（1位買取ひよこ7,300円）です。ポケカBOX192種（30th 18,300・ハドウシーカー6,500・アビスアイ7,100・'
        'メガシンフォニア7,200・メガブレイブ7,400・MEGAドリームex 10,800・ブラックボルト19,300・151 39,000・'
        '超電ブレイカー23,000など）とHEROINES PRECIOUS 12,000円、PSA10 19枚（リーリエ#397 9,000,000円・'
        'ロイヤルマスク#085 10,000,000円・マリオピカチュウ4,380,000円など）は全件据え置きです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}

for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    'シンソク 公式 郵送買取価格一覧 2026-12-10 11:00 JST（/api/items でポケカBOX192件・ワンピBOX25件・'
    'HEROINES PRECIOUS1件を全件取得し、PSA10は790件から型番＋PSA10タグが一意に一致した19枚を照合。'
    '変動はワンピBOX4件＝EB-05 8,100・PRB-02 9,100・EB-03 10,600・OP-18 6,400、'
    'ポケカBOXとPSA10は全件据え置き／https://shinsoku-tcg.com/yuso-kaitori）',
]

for s in d['stores']:
    if s['id'] == 'shinsoku':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 11:00にポケカBOX192種・ワンピBOX25種・HEROINES PRECIOUS・PSA10 19枚を再取得。'
            'ワンピBOXが4件変動（EB-05 7,600→8,100でネクストジェンと2位タイ、PRB-02 8,600→9,100で単独2位、'
            'EB-03 10,500→10,600、OP-18 6,500→6,400）。'
            'ポケカBOX（30th 18,300・ハドウシーカー6,500・アビスアイ7,100・メガシンフォニア7,200・'
            'メガブレイブ7,400・MEGAドリームex 10,800・151 39,000など）とHEROINES PRECIOUS 12,000、'
            'PSA10は全件据え置き。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('\nupdatedAt', d['meta']['updatedAt'])
print('notices', len(d['meta']['notices']), len(d['notices']))
