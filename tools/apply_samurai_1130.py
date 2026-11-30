#!/usr/bin/env python3
"""買取サムライ（@kaitori_samurai）の2026-11-30買取表（BOX画像4枚）を data.json に反映する。
出典: https://x.com/kaitori_samurai/status/2127266215307641165 （2026-11-30 13:59 JST投稿）
画像はポケモン①（https://pbs.twimg.com/media/HYWRWJobIAA1Yc4.jpg）と
ワンピース（https://pbs.twimg.com/media/HYWRWJjbwAAjKOC.jpg）を原寸DLして1件ずつ目視照合した。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

URL = 'https://x.com/kaitori_samurai/status/2127266215307641165'
ASOF = '2026-11-30'

# box_id: (sealed, opened or None)
samurai = {
    'hadou': (6700, 5600), '30th': (15000, 13000), 'megabrave': (6500, 5400),
    'infernox': (14000, 10000), 'terastal': (14500, 13000), 'f151': (38000, 35000),
    'supervolt': (22000, 15000), 'paradise': (15000, None), 'blackbolt': (21000, 16000),
    'whiteflare': (20000, 15500), 'rocket': (19000, None), 'heatwave': (17200, 12000),
    'munikis': (6800, 6000), 'ninjaspinner': (7000, 6000), 'abysseye': (6200, 5500),
    'stormemerald': (6400, 5200), 'megasymphonia': (6300, 5400), 'megadream': (10000, 9000),
    'op18': (6000, None), 'eb05': (6500, None), 'op17': (6000, None), 'op16': (7200, None),
    'op01': (30500, None), 'op05': (35500, None), 'eb01': (18000, None), 'eb02': (20000, None),
    'eb03': (9500, None), 'eb04': (13000, None), 'prb01': (18000, None), 'prb02': (9400, None),
}

boxes = {b['id']: b for b in d['boxes']}
for box_id, (sealed, opened) in samurai.items():
    b = boxes.get(box_id)
    if not b:
        print('missing box', box_id)
        continue
    offers = [o for o in b.get('offers', []) if not (o['storeId'] == 'samurai' and o.get('type') == 'buy')]
    offers.append({'storeId': 'samurai', 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                   'asOf': ASOF, 'source': 'actual', 'sourceUrl': URL})
    if opened is not None:
        offers.append({'storeId': 'samurai', 'type': 'buy', 'cond': 'opened', 'price': opened,
                       'asOf': ASOF, 'source': 'actual', 'sourceUrl': URL})
    b['offers'] = offers

for s in d['stores']:
    if s['id'] == 'samurai':
        s['lastChecked'] = ASOF

d['meta']['updatedAt'] = '2026-11-30T14:25:00+09:00'
d['meta']['disclaimer'] = ('個人用プロトタイプです。掲載価格は2026-11-27〜30に店舗X・各店サイト・集計サイト・お宝創庫グループPOSで確認した実データのみを収録しています（未確認店舗は空欄）。'
                           '売る前に必ず各店の最新買取表と店頭査定を確認してください。')

src = d['meta'].get('sources', [])
line = '買取サムライ X @kaitori_samurai 11/30買取表（ポケモン①・②／ワンピBOX／シングル、https://x.com/kaitori_samurai/status/2127266215307641165）'
if line not in src:
    src = [x for x in src if not x.startswith('買取サムライ X @kaitori_samurai 11/29')]
    src.append(line)
d['meta']['sources'] = src

notices = d['meta'].setdefault('notices', [])
new_notices = [
    {
        'date': '2026-11-30',
        'shop': '買取サムライ',
        'storeId': 'samurai',
        'game': 'pokeca',
        'title': '11/30買取表：ハドウシーカー6,700（+200）／全体的に微減',
        'body': ('ハドウシーカー シュリ有¥6,700（+¥200）・無¥5,600、30th CELEBRATION ¥15,000／¥13,000（-¥500）、'
                 'ストームエメラルダ ¥6,400／¥5,200、アビスアイ ¥6,200／¥5,500、ニンジャスピナー ¥7,000／¥6,000、'
                 'ムニキスゼロ ¥6,800／¥6,000、メガドリームex ¥10,000／¥9,000、インフェルノX ¥14,000／¥10,000、'
                 'メガブレイブ ¥6,500／¥5,400、151 ¥38,000／¥35,000、超電ブレイカー ¥22,000／¥15,000、'
                 'ブラックボルト ¥21,000／¥16,000、ホワイトフレア ¥20,000／¥15,500、熱風のアリーナ ¥17,200／¥12,000。'
                 'ロケット団の栄光はシュリンク無し「〆切」のため有¥19,000のみ。持ち込みは14-19時、規定数で締切。'),
    },
    {
        'date': '2026-11-30',
        'shop': '買取サムライ',
        'storeId': 'samurai',
        'game': 'onepiece',
        'title': '11/30買取表：神の支配6,000（+200）／OP-17・EB-05などは微減',
        'body': ('神の支配【OP-18】¥6,000（+¥200）、世界最強の戦士【OP-17】¥6,000（-¥300）、Heroines vol.2【EB-05】¥6,500（-¥500）、'
                 '決戦の刻【OP-16】¥7,200（-¥600）、Heroines Edition【EB-03】¥9,500（-¥300）、EGGHEAD CRISIS【EB-04】¥13,000（-¥200）、'
                 'THE BEST vol.2【PRB-02】¥9,400（-¥200）。ロマンスドーン【OP-01】¥30,500、新時代の主役【OP-05】¥35,500、'
                 'メモリアルコレクション【EB-01】¥18,000、Anime 25th【EB-02】¥20,000、THE BEST【PRB-01】¥18,000は据え置き。'),
    },
]
for n in reversed(new_notices):
    notices.insert(0, n)
d['meta']['notices'] = notices

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('samurai boxes updated:', len(samurai))
