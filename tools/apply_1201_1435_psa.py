#!/usr/bin/env python3
"""リプレイ名古屋大須店 12/01 13:31 のPSA10超強化買取表（当日のみ有効）を data.json に反映する。

出典: https://x.com/replay_oosu/status/2127621651353477138（画像9枚を原寸DLし、カード絵柄と
カード面の名前・価格を1枚ずつ目視照合。登録済みの51枚のうち、名前と絵柄が一致した分のみ更新）
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

URL = 'https://x.com/replay_oosu/status/2127621651353477138'
NOTE = 'リプレイ大須 12/01 PSA10超強化買取表（当日のみ有効・受付13:30〜）'
ASOF = '2026-12-01'

prices = {
    # 画像1（ポンチョ・ごっこ）
    'psa-mario-pikachu-294': 5000000,
    'psa-luigi-pikachu-296': 2650000,
    'psa-rp-poncho-greninja': 3200000,
    'psa-rp-poncho-charizard': 2500000,
    'psa-rp-poncho-tyranitar': 2450000,
    'psa-rp-poncho-rayquaza': 2200000,
    'psa-rp-poncho-magikarp': 1930000,
    'psa-rp-gyarados-pikachu': 1900000,
    'psa-rp-skull-pikachu': 2150000,
    # 画像3（サポートSR）
    'psa-rp-lillie-a': 2100000,
    'psa-lillie-moon': 1130000,
    'psa-rp-acerola': 1530000,
    'psa-rp-occultmania': 680000,
    'psa-alola-friends': 535000,
    'psa-rp-sana': 380000,
    'psa-lusamine-120': 400000,
    'psa-lusamine-055': 235000,
    'psa-lisia-104': 230000,
    'psa-sightseer-192': 230000,
    # 画像5（TAG TEAM）
    'psa-rp-latias': 915000,
    'psa-rp-gengar-mimikyu': 500000,
    'psa-rp-mewtwo-mew': 415000,
    'psa-rp-pikachu-zekrom-b': 460000,
    'psa-rp-reshiram-charizard': 260000,
    'psa-rp-umbreon-darkrai': 250000,
    'psa-rp-gardevoir-sylveon': 230000,
    'psa-rp-magikarp-wailord': 295000,
    'psa-rp-arceus-trio': 180000,
    # 画像6（VMAX）
    'psa-rp-vaporeon': 930000,
    'psa-rp-jolteon': 930000,
    'psa-rp-flareon': 705000,
    'psa-rp-rayquaza-vmax': 880000,
    'psa-rp-umbreon-vmax': 700000,
    'psa-rp-gengar-vmax': 345000,
    'psa-rp-sylveon-vmax': 182000,
    'psa-rp-glaceon': 110000,
    'psa-rp-leafeon': 91000,
    'psa-rp-espeon': 53000,
}

cards = {c['id']: c for c in d['psaCards']}
changed = []
for cid, price in prices.items():
    c = cards.get(cid)
    if c is None:
        raise SystemExit('unknown psa card ' + cid)
    offers = [o for o in c['offers'] if o['storeId'] == 'replay']
    old = offers[0]['price'] if offers else None
    c['offers'] = [o for o in c['offers'] if o['storeId'] != 'replay']
    c['offers'].append({'storeId': 'replay', 'type': 'buy', 'price': price, 'asOf': ASOF,
                        'source': 'actual', 'sourceUrl': URL, 'note': NOTE})
    changed.append((cid, c['name'], old, price))

P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
for cid, name, old, new in sorted(changed, key=lambda x: -abs((x[3] or 0) - (x[2] or 0))):
    print(f'{cid:26s} {name:22s} {old} -> {new}')
print('updated', len(changed))
