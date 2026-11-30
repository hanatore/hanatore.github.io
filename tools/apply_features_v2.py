#!/usr/bin/env python3
"""v2機能（差がある順・最新弾・価格帯・最低保証・店舗別一覧）用のデータを追加する。

- latestSets: ホームの「最新弾」ショートカット定義（弾を増やすときはここに足す）
- guarantees: 店のX/公式で内容を確認できた最低保証だけを収録（推測は入れない）
"""
import json, pathlib, datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
p = BASE / 'data.json'
data = json.loads(p.read_text(encoding='utf-8'))

data['latestSets'] = {
    'pokeca': [
        {'label': 'ハドウシーカー', 'code': 'M7', 'set': 'M7 ハドウシーカー',
         'boxId': 'hadou', 'release': '2026-11-27'},
    ],
    'onepiece': [
        {'label': '神の支配', 'code': 'OP-18', 'boxId': 'op18', 'release': '2026-11-21'},
    ],
}

SANYODO_COND = [
    '各種エネルギー・グッズ・スタジアム・ポケモンのどうぐのSRは対象外',
    'キズ有は対象外',
    '予告なく終了する場合あり',
    '買取UPキャンペーンは対象外',
]
TAKARAJIMA_COND = [
    'レギュレーションH以降のみ対象',
    'SRはポケモンとサポートのみ対象',
    '状態によってはお返しする場合あり',
    '上限枚数に達し次第終了',
]

data['guarantees'] = [
    {
        'storeId': 'sanyodo', 'game': 'pokeca',
        'label': 'SAR・SR・UR・HR・CSR', 'amount': 250,
        'conditions': SANYODO_COND,
        'note': '大須店限定キャンペーン',
        'asOf': '2026-11-30', 'source': 'actual',
        'sourceUrl': 'https://x.com/sanyodoTCG_osu/status/2127243235064213658',
    },
    {
        'storeId': 'sanyodo', 'game': 'pokeca',
        'label': 'AR・CHR', 'amount': 100,
        'conditions': SANYODO_COND,
        'note': '大須店限定キャンペーン',
        'asOf': '2026-11-30', 'source': 'actual',
        'sourceUrl': 'https://x.com/sanyodoTCG_osu/status/2127243235064213658',
    },
    {
        'storeId': 'sanyodo', 'game': 'pokeca',
        'label': 'RR（レギュH以降）', 'amount': 20,
        'conditions': SANYODO_COND,
        'note': '大須店限定キャンペーン',
        'asOf': '2026-11-30', 'source': 'actual',
        'sourceUrl': 'https://x.com/sanyodoTCG_osu/status/2127243235064213658',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'SAR・SR（レギュH以降）', 'amount': 200,
        'conditions': TAKARAJIMA_COND,
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'AR（レギュH以降）', 'amount': 100,
        'conditions': ['30th CELEBRATION（M6a）のARは70円保証'] + TAKARAJIMA_COND[1:],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'RR（レギュH以降）', 'amount': 10,
        'conditions': TAKARAJIMA_COND,
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'SR・SAR（レギュG以前）', 'amount': 100,
        'conditions': TAKARAJIMA_COND[1:],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'AR・CHR（レギュG以前）', 'amount': 50,
        'conditions': TAKARAJIMA_COND[1:],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'RR・RRR（レギュG以前）', 'amount': 5,
        'conditions': TAKARAJIMA_COND[1:],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'キズ有 SR・SAR', 'amount': 100,
        'conditions': ['キズ有でも保証', 'SRはポケモンとサポートのみ対象', '上限枚数に達し次第終了'],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'キズ有 AR・CHR', 'amount': 50,
        'conditions': ['キズ有でも保証', '上限枚数に達し次第終了'],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'takarajima', 'game': 'pokeca',
        'label': 'キズ有 RR・RRR', 'amount': 5,
        'conditions': ['キズ有でも保証', '上限枚数に達し次第終了'],
        'note': '店頭掲示の買取保証表',
        'asOf': '2026-11-17', 'source': 'actual',
        'sourceUrl': 'https://x.com/shikatsu_card/status/2122913098994790718',
    },
    {
        'storeId': 'amtaf', 'game': 'pokeca',
        'label': 'ハドウシーカー（M7）AR', 'amount': 300,
        'conditions': [
            '数量限定・美品のみ対象',
            '相場変動により予告なく終了・表示価格の適用外となる場合あり',
            'カードの状態によっては表示価格より大幅に減額する場合あり',
        ],
        'note': 'M7 AR全種の買取保証',
        'asOf': '2026-11-29', 'source': 'actual',
        'sourceUrl': 'https://x.com/AMTAF_SHOP_2/status/2126872414319697979',
    },
]

data['meta']['version'] = '0.5.0'
data['meta']['updatedAt'] = datetime.datetime.now(
    datetime.timezone(datetime.timedelta(hours=9))).replace(microsecond=0).isoformat()

srcs = data['meta'].setdefault('sources', [])
for s in [
    '三洋堂トレカ館 大須店 X @sanyodoTCG_osu ポケカ買取保証（2026-11-30 12:28・SAR/SR/UR/HR/CSR ¥250・AR/CHR ¥100・RR ¥20）',
    '宝島 師勝店 X @shikatsu_card 固定ポストのポケカ買取保証表（2026-11-17更新）',
    'AMTAF 名古屋店 X @AMTAF_SHOP_2 ハドウシーカーAR 300円買取保証（2026-11-29 11:54）',
]:
    if s not in srcs:
        srcs.append(s)

p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print('guarantees:', len(data['guarantees']), 'latestSets:', {k: len(v) for k, v in data['latestSets'].items()})
