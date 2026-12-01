#!/usr/bin/env python3
"""2026-12-01 14:35時点（14時以降更新組）の買取表を data.json に反映する。

出典（すべて原寸画像/公式ページを目視で照合）:
  買取サムライ 12/01 14:00 ポケモン①BOX買取表  https://x.com/kaitori_samurai/status/2127628851585089592
  買取番長     12/01 14:11 ポケカ買取表・14:12 30th・14:09 ワンピ  https://x.com/KaitoriBancho/status/2127631621008609773
                                                              https://x.com/KaitoriBancho/status/2127631953117778160
                                                              https://x.com/KaitoriBancho/status/2127631266585682120
  リプレイ大須 12/01 12:39 30th ピックアップ買取（当日のみ・受付13:30〜）  https://x.com/replay_oosu/status/2127608528022184245
  PDG名駅      12/01 12:54 BOX買取表（2026年12月1日更新）  https://x.com/PDG_nagoya/status/2127612304829435946
  買取ホムラ   公式サイト ポケカBOX買取表・ワンピBOX買取表 最終更新 2026-12-01 12:11
               https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/
               https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/
               （OP-16/OP-17 は同社価格推移ページ 12/01 12:11）
  アムタフ     営業時間・定休日の表記修正（水〜日 12:00-19:30／月火定休）
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

ASOF = '2026-12-01'

SAMURAI = 'https://x.com/kaitori_samurai/status/2127628851585089592'
BANCHO_PK = 'https://x.com/KaitoriBancho/status/2127631621008609773'
BANCHO_30 = 'https://x.com/KaitoriBancho/status/2127631953117778160'
BANCHO_OP = 'https://x.com/KaitoriBancho/status/2127631266585682120'
REPLAY_PICK = 'https://x.com/replay_oosu/status/2127608528022184245'
PDG_BOX = 'https://x.com/PDG_nagoya/status/2127612304829435946'
HOMURA_PK = 'https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/'
HOMURA_OP = 'https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/'

# box_id: {store_id: (sealed, opened)}
UPDATES = {
    'samurai': {
        'hadou': (6600, 6000), '30th': (14800, 13000), 'megabrave': (6200, 5400),
        'infernox': (13500, 10000), 'terastal': (14000, 13000), 'f151': (35000, 32000),
        'supervolt': (22000, 15000), 'paradise': (14500, None), 'blackbolt': (20000, 16000),
        'whiteflare': (19000, 15500), 'rocket': (18000, 'none'), 'heatwave': (16800, 12000),
        'munikis': (6300, 5800), 'ninjaspinner': (6300, 5800), 'abysseye': (6100, 5400),
        'stormemerald': (6200, 5200), 'megasymphonia': (6100, 5400), 'megadream': (9500, 8500),
    },
    'bancho': {
        'hadou': (6100, 5600), '30th': (15500, 14500), 'megadream': (9000, 8500),
        'blackbolt': (20500, 15000), 'whiteflare': (20000, 14500), 'heatwave': (17000, 12000),
        'rocket': (19200, 14500), 'terastal': (14000, 11500), 'megasymphonia': (5800, 'none'),
        'megabrave': (6100, 'none'), 'infernox': (14000, 9000), 'supervolt': (26000, 16000),
        'paradise': (14500, 10000), 'munikis': (6700, 6200), 'ninjaspinner': (6500, 5800),
        'abysseye': (6200, 5500), 'stormemerald': (6100, 5200), 'op18': (6400, None),
    },
    'replay': {
        '30th': (16000, None),
    },
    'pdg': {
        '30th': (14000, None), 'paradise': (14000, None),
    },
    'homura': {
        'hadou': (6000, 5500), '30th': (15500, 14000), 'megabrave': (6200, 5500),
        'terastal': (15000, 14500), 'f151': ('none', 35000), 'supervolt': (26000, 25000),
        'paradise': (15000, 14200), 'blackbolt': ('none', 18000), 'whiteflare': ('none', 17000),
        'rocket': ('none', 17000), 'heatwave': (16600, 16000), 'munikis': (7000, 6600),
        'abysseye': (5800, 5400), 'megasymphonia': (5800, 5200),
        # 12/01の一覧に掲載がなくなったBOX（インフェルノX・ニンジャスピナー・ストームエメラルダ・メガドリームex）
        # は買取ページごと掲載なし → 既存の11/29オファーを削除する
        'infernox': ('delete', None), 'ninjaspinner': ('delete', None),
        'stormemerald': ('delete', None), 'megadream': ('delete', None),
        # ワンピBOX
        'eb03': (8500, None), 'eb04': (13000, None), 'eb02': (20000, None), 'eb01': (19000, None),
        'op05': (38000, None), 'op01': (30500, None), 'prb01': (18000, None), 'prb02': (8600, None),
        'op17': (5500, None), 'op16': (6500, None),
    },
}

URL = {
    'samurai': SAMURAI,
    'bancho': BANCHO_PK,
    'replay': REPLAY_PICK,
    'pdg': PDG_BOX,
    'homura': HOMURA_PK,
}
NOTE = {
    ('samurai', 'hadou'): 'サムライ 12/01 14:00 ポケモン①BOX買取表（画像を目視照合）',
    ('replay', '30th'): 'リプレイ 12/01 ピックアップ買取（当日のみ有効・受付13:30〜・シュリンク付きのみ・満額買取のみ・数量限定）',
    ('pdg', '30th'): 'PDG名駅 12/01 BOX買取表（2026年12月1日更新・シュリンク区分なしの単一価格）',
    ('pdg', 'paradise'): 'PDG名駅 12/01 BOX買取表（2026年12月1日更新・シュリンク区分なしの単一価格）',
    ('homura', 'f151'): 'ホムラ 12/01 12:11更新・シュリンク有りは買取ページ掲載なし／シュリンク無しのみ35,000',
    ('homura', 'blackbolt'): 'ホムラ 12/01 12:11更新・シュリンク有りは掲載なし／シュリンク無しのみ18,000',
    ('homura', 'whiteflare'): 'ホムラ 12/01 12:11更新・シュリンク有りは掲載なし／シュリンク無しのみ17,000',
    ('homura', 'rocket'): 'ホムラ 12/01 12:11更新・シュリンク有りは掲載なし／シュリンク無しのみ17,000',
    ('bancho', 'op18'): '番長 12/01 14:09 ワンピ買取表（BOX・テープ付き）',
    ('bancho', 'rocket'): '番長 12/01 14:11 ポケカ買取表（上=シュリンク有／下=シュリンク無）',
}

boxes = {b['id']: b for b in d['boxes']}
changes = []
removed = []

for store, table in UPDATES.items():
    for bid, (sealed, opened) in table.items():
        b = boxes.get(bid)
        if b is None:
            raise SystemExit(f'unknown box {bid}')
        offers = b['offers']
        # 既存のこの店の買取オファーを除去してから入れ直す（重複防止）
        existing = [o for o in offers if o['storeId'] == store and o.get('type') == 'buy']
        for o in existing:
            offers.remove(o)
        if sealed == 'delete':
            removed.append((store, bid, [(o.get('cond'), o.get('price')) for o in existing]))
            continue
        new = []
        if sealed not in (None, 'none'):
            src = BANCHO_30 if (store, bid) == ('bancho', '30th') else (
                BANCHO_OP if (store, bid) == ('bancho', 'op18') else (
                    HOMURA_OP if (store == 'homura' and b['game'] == 'onepiece') else URL[store]))
            note = NOTE.get((store, bid))
            new.append({'storeId': store, 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                        'asOf': ASOF, 'source': 'actual', 'sourceUrl': src})
            if note:
                new[-1]['note'] = note
        if isinstance(opened, int):
            src = HOMURA_OP if (store == 'homura' and b['game'] == 'onepiece') else URL[store]
            new.append({'storeId': store, 'type': 'buy', 'cond': 'opened', 'price': opened,
                        'asOf': ASOF, 'source': 'actual', 'sourceUrl': src})
        old_by_cond = {o.get('cond'): o.get('price') for o in existing}
        new_by_cond = {o['cond']: o['price'] for o in new}
        # 既存オファーの位置を保つため、いったん全店オファーを作り直す
        offers.extend(new)
        changes.append((store, bid, old_by_cond, new_by_cond))

# 店舗の営業時間修正（アムタフ大須）
for s in d['stores']:
    if s['id'] == 'amtaf':
        old = s['hours']
        s['hours'] = '水〜日 12:00-19:30（月曜・火曜定休）'
        s['lastChecked'] = ASOF
        s['note'] = (s.get('note') or '').rstrip()
        print('amtaf hours:', old, '->', s['hours'])

# 出典を追加
new_sources = [
    '買取サムライ X @kaitori_samurai 12/01 14:00 ポケモン①BOX買取価格表（画像4枚を原寸DL→目視照合／https://x.com/kaitori_samurai/status/2127628851585089592）',
    '買取番長 X @KaitoriBancho 12/01 14:11 ポケカ買取表・14:12 30th CELEBRATION・14:09 ワンピBOX（画像を原寸DL→目視照合／https://x.com/KaitoriBancho/status/2127631621008609773 ・https://x.com/KaitoriBancho/status/2127631953117778160 ・https://x.com/KaitoriBancho/status/2127631266585682120）',
    'トレカ専門店 リプレイ名古屋大須店 X @replay_oosu 12/01 30th Celebration未開封BOX ¥16,000ピックアップ買取（当日のみ有効・受付13:30〜・シュリ付きのみ／https://x.com/replay_oosu/status/2127608528022184245）',
    'PDG Collector\'s Shop 名古屋駅前店 X @PDG_nagoya 12/01 12:54 BOX買取表（2026年12月1日更新・10種／https://x.com/PDG_nagoya/status/2127612304829435946）',
    '買取ホムラ 公式サイト ポケカBOX買取表・ワンピBOX買取表 最終更新 2026-12-01 12:11（https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/ ・https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/）',
    'アムタフ（AMTAF）名古屋大須店 営業時間 水〜日12:00-19:30・月火定休（公式告知に合わせて表記修正）',
]
for s in new_sources:
    if s not in d['meta']['sources']:
        d['meta']['sources'].append(s)

d['meta']['updatedAt'] = '2026-12-01T14:45:00+09:00'
d['meta']['version'] = '0.8.3'

P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

print('updated offers:', len(changes))
for store, bid, old, new in changes:
    print(f'  {store:8s} {bid:14s} {old} -> {new}')
print('removed:')
for store, bid, old in removed:
    print(f'  {store:8s} {bid:14s} {old}')
