#!/usr/bin/env python3
"""2026-11-30 追加店舗4件（買取ひよこ／リプレイ名古屋大須店／PDG名古屋駅前店／Vault名古屋）を data.json に反映する。

買取ひよこ（@kaitorihiyoko）
  表画像: https://x.com/kaitorihiyoko/status/2127257919360217481 （2026-11-30 13:26 JST・固定ポスト）
    画像4枚を原寸DLして目視照合（downloads/hiyoko/HYWJy*.png）
    ・ポケモンカード（BOX＋パック＋シングル）514x534 → pk_left/pk_right に分割して3倍拡大で1件ずつ照合
    ・ポケモンカードその他 / ワンピース＋ドラゴンボール＋その他カード / その他商品
  価格更新（表より新しい投稿）
    ・https://x.com/kaitorihiyoko/status/2127284850701033859 （15:13 JST）ハドウシーカー 6,600／5,900・パック120
    ・https://x.com/kaitorihiyoko/status/2127292222618189970 （15:42 JST）30th CELEBRATION パック320
リプレイ名古屋大須店（@replay_oosu）
  固定ポスト https://x.com/replay_oosu/status/2127255354816037142 （11/30 13:16 JST・当日のみ有効）
  画像7枚はすべて「PSA10 超強化買取表」（鑑定品のみ・カード名の記載なし）のため data.json の価格には入れない。
PDG Collector's Shop 名古屋駅前店（@PDG_nagoya）
  11/30投稿の買取表は PSA10（ワンピース／遊戯王）のみで、未開封BOX・未鑑定シングルの表は確認できなかったため店舗情報のみ。
Vault名古屋（@Vault_Nagoya）
  買取表はXの入荷情報が中心。プロフィールの「最新買取状況」は査定ステータス表（Googleスプレッドシート）で価格表ではないため店舗情報のみ。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
ASOF = '2026-11-30'
HIYOKO_URL = 'https://x.com/kaitorihiyoko/status/2127257919360217481'
HIYOKO_UPDATE_HADOU = 'https://x.com/kaitorihiyoko/status/2127284850701033859'
HIYOKO_UPDATE_30TH_PACK = 'https://x.com/kaitorihiyoko/status/2127292222618189970'

# --- 店舗 ---
new_stores = [
    {
        'id': 'hiyoko',
        'name': '買取ひよこ🐣（郵送買取専門店）',
        'short': '買取ひよこ',
        'area': '郵送（全国）／実店舗なし',
        'address': '郵送先は公式LINEの予約時に案内（店舗なし）',
        'hours': '公式LINEで24時間受付（発送は予約番号の返信後）',
        'tel': '',
        'x': 'kaitorihiyoko',
        'games': ['pokeca', 'onepiece'],
        'lastChecked': ASOF,
        'note': ('郵送買取専門（店頭なし・全国対応）。公式LINEで「予約」と商品名・数量・価格を送り、予約番号の返信後に発送する方式。'
                 '商品到着の翌日から3営業日以内に振込（平均1.2日実績）。パック買取は各10パックから。'
                 '11/30の表はポケカBOX29種＋ワンピBOX13種を掲載し、BOXはシュリンク有／無の2価格、または単一価格。'),
        'sourceType': 'actual',
        'methods': ['郵送買取'],
        'areaKey': '郵送',
        'xBuy': 'kaitorihiyoko',
        'buybackUrl': 'https://lin.ee/LlLFcrD',
    },
    {
        'id': 'replay',
        'name': 'トレカ専門店 リプレイ名古屋大須店',
        'short': 'リプレイ大須',
        'area': '大須',
        'address': '名古屋市中区大須3-30-1 中日大須ビル 2F',
        'hours': '12:00-20:00（不定休）',
        'tel': '052-228-3665',
        'x': 'replay_oosu',
        'games': ['pokeca', 'onepiece'],
        'lastChecked': ASOF,
        'note': ('店頭買取。買取受付は当日のX告知どおり（11/30は13:30〜・当日のみ有効）。'
                 '11/30の買取表はPSA10鑑定品の「超強化買取表」7枚のみで、未開封BOX・未鑑定シングルの価格表は公開されていない。'
                 'PSA10は1枚から高額買取、状態・相場・在庫で変動、ダメージ大は買取不可。'),
        'sourceType': 'actual',
        'methods': ['店頭買取'],
        'areaKey': '大須',
        'xBuy': 'replay_oosu',
        'buybackUrl': 'https://replay052.base.shop/',
    },
    {
        'id': 'pdg',
        'name': "PDG Collector's Shop 名古屋駅前店",
        'short': 'PDG名駅',
        'area': '名駅（名古屋駅 徒歩3分）',
        'address': '名古屋市中村区椿町14-12 セントラルWEST名駅ビル 5F',
        'hours': '13:00-20:00（買取受付19:30まで）／月曜は15:00開店',
        'tel': '',
        'x': 'PDG_nagoya',
        'games': ['pokeca', 'onepiece'],
        'lastChecked': ASOF,
        'note': ('PSA鑑定品とシングル中心の買取（旧裏・カードeも買取）。11/30の買取表はPSA10のワンピース表と遊戯王表のみで、'
                 'ポケカBOX・未鑑定シングルの表はこの日の投稿からは確認できず価格は未収録。'
                 '買取表に載っていない商品は買取対象外、枚数限定。販売品の全国郵送対応あり（送料別）。'),
        'sourceType': 'actual',
        'methods': ['店頭買取'],
        'areaKey': '名駅',
        'xBuy': 'PDG_nagoya',
        'buybackUrl': 'https://pdg-collectorsshop.com/',
    },
    {
        'id': 'vault',
        'name': 'Vault名古屋（PSA買取・Goldin公式パートナー）',
        'short': 'Vault名古屋',
        'area': '大須',
        'address': '名古屋市中区大須3-11-29 ハユネ山田 2F',
        'hours': '13:00-20:00（受付19:30まで）',
        'tel': '',
        'x': 'Vault_Nagoya',
        'games': ['pokeca', 'onepiece'],
        'lastChecked': ASOF,
        'note': ('PSA鑑定品の買取が中心（Goldin公式パートナー）。高価買取・即日現金対応、全国郵送買取あり（LINEで申込）。'
                 'XはPSA10の入荷・販売情報が中心で価格表の画像投稿はなく、プロフィールの「最新買取状況」は買取番号ごとの査定ステータス表のため価格は未収録。'),
        'sourceType': 'actual',
        'methods': ['店頭買取', '郵送買取'],
        'areaKey': '大須',
        'xBuy': 'Vault_Nagoya',
        'buybackUrl': 'https://lin.ee/MyGvEhM',
    },
]

have = {s['id'] for s in d['stores']}
for s in new_stores:
    if s['id'] not in have:
        d['stores'].append(s)

# --- 買取ひよこ 11/30 ポケカBOX（表画像を目視照合。左列=シュリンク有/無、右列=単一価格）---
# box_id: (sealed, opened, note)
hiyoko_pk = {
    'hadou': (6600, 5900, '15:13の価格更新（表画像は6,800／6,000）／パック120円'),
    '30th': (15200, 14300, 'パック280円→15:42に320円へ更新'),
    'stormemerald': (5800, None, '表記は単一価格（シュリンク有無の区別なし）／パック70円'),
    'abysseye': (6300, None, '表記は単一価格／パック80円'),
    'ninjaspinner': (6800, None, '表記は単一価格／パック90円'),
    'munikis': (7000, None, '表記は単一価格／パック100円'),
    'megadream': (10000, None, '表記は単一価格／パック550円'),
    'infernox': (14000, None, '表記は単一価格／パック150円'),
    'megabrave': (6600, None, '表記は単一価格／パック80円'),
    'megasymphonia': (6200, None, '表記は単一価格／パック90円'),
    'blackbolt': (21000, None, '表記は単一価格／パック410円'),
    'whiteflare': (20200, None, '表記は単一価格／パック370円'),
    'rocket': (20000, None, '表記は単一価格／パック200円'),
    'heatwave': (17500, None, '表記は単一価格／パック280円'),
    'terastal': (15500, None, '表記は単一価格／パック680円'),
    'supervolt': (25800, None, '表記は単一価格／パック310円'),
    'paradise': (14700, None, '表記は単一価格／パック200円'),
    'f151': (39800, None, '表記は単一価格／パック1,500円'),
}
# --- 買取ひよこ 11/30 ワンピBOX（すべて単一価格）---
hiyoko_op = {
    'op01': (32000, 'パック買取なし'),
    'op05': (40000, 'パック買取なし'),
    'eb02': (27000, 'パック610円'),
    'eb01': (20000, 'パック260円'),
    'prb01': (20000, 'パック買取なし'),
    'op03': (15500, 'パック50円'),
    'op04': (15500, 'パック買取なし'),
    'op09': (15500, 'パック170円'),
    'op07': (14500, 'パック買取なし'),
    'op12': (15000, 'パック200円'),
    'eb04': (14300, 'パック240円'),
    'prb02': (9300, 'パック買取なし'),
    'heroinesprecious': (13200, 'パック買取なし'),
    'op13': (13000, 'パック180円'),
    'op10': (10800, 'パック230円'),
    'op08': (10500, 'パック80円'),
    'eb03': (10300, 'パック90円'),
    'op14': (7300, 'パック80円'),
    'op16': (7400, 'パック50円'),
    'op15': (7200, 'パック50円'),
    'op18': (6000, 'パック70円'),
    'eb05': (6500, 'パック60円'),
    'op17': (5600, 'パック40円'),
}

boxes = {b['id']: b for b in d['boxes']}


def put(box_id, sealed, opened, note, game):
    b = boxes.get(box_id)
    if not b:
        print('missing box', box_id)
        return 0
    offers = [o for o in b.get('offers', [])
              if not (o['storeId'] == 'hiyoko' and o.get('type') == 'buy')]
    url = HIYOKO_UPDATE_HADOU if box_id == 'hadou' else HIYOKO_URL
    offers.append({'storeId': 'hiyoko', 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                   'asOf': ASOF, 'source': 'actual', 'sourceUrl': url, 'note': note})
    if opened is not None:
        offers.append({'storeId': 'hiyoko', 'type': 'buy', 'cond': 'opened', 'price': opened,
                       'asOf': ASOF, 'source': 'actual', 'sourceUrl': url, 'note': note})
    b['offers'] = offers
    return 1


n = 0
for bid, (sealed, opened, note) in hiyoko_pk.items():
    n += put(bid, sealed, opened, note, 'pokeca')
for bid, (sealed, note) in hiyoko_op.items():
    n += put(bid, sealed, None, note, 'onepiece')
print('hiyoko offers added for boxes:', n)

# --- meta ---
d['meta']['updatedAt'] = '2026-11-30T16:05:00+09:00'
src = d['meta'].setdefault('sources', [])
add_src = [
    ('買取ひよこ🐣郵送買取店 X @kaitorihiyoko 11/30買取価格表（ポケカBOX29種＋パック＋シングル／ワンピBOX13種／ドラゴンボール・その他カード、'
     f'{HIYOKO_URL}）と同日の価格更新（ハドウシーカー 6,600／5,900・パック120：{HIYOKO_UPDATE_HADOU}、30th パック320：{HIYOKO_UPDATE_30TH_PACK}）'),
    ('トレカ専門店 リプレイ名古屋大須店 X @replay_oosu 11/30 PSA10超強化買取表7枚（当日のみ有効・https://x.com/replay_oosu/status/2127255354816037142）'),
    ("PDG Collector's Shop 名古屋駅前店 X @PDG_nagoya 11/30 ワンピースPSA10買取表・遊戯王買取表（https://x.com/PDG_nagoya/status/2127249504512758159）"),
    ('Vault名古屋 X @Vault_Nagoya 店舗・買取案内（プロフィール／https://x.com/Vault_Nagoya、公式HP https://pdg-collectorsshop.com/ 名古屋駅前店、買取状況シート）'),
]
for line in add_src:
    if line not in src:
        src.append(line)
d['meta']['sources'] = src

notices = d['meta'].setdefault('notices', [])
notices = [x for x in notices if x.get('storeId') not in ('hiyoko', 'replay', 'pdg', 'vault')]
new_notices = [
    {
        'date': ASOF, 'shop': '買取ひよこ🐣郵送買取店', 'storeId': 'hiyoko', 'game': 'pokeca',
        'title': '郵送買取の買取ひよこを追加（11/30表：ハドウシーカー6,600／5,900・151が39,800）',
        'body': ('ハドウシーカー シュリ有¥6,600・無¥5,900（15:13に表の6,800／6,000から値下げ・パック120円）、30th CELEBRATION ¥15,200／¥14,300（パック320円）、'
                 '151 ¥39,800、超電ブレイカー ¥25,800、ブラックボルト ¥21,000、ホワイトフレア ¥20,200、ロケット団の栄光 ¥20,000、'
                 '熱風のアリーナ ¥17,500、テラスタルフェスex ¥15,500、楽園ドラゴーナ ¥14,700、インフェルノX ¥14,000、'
                 'メガドリームex ¥10,000、ムニキスゼロ ¥7,000、ニンジャスピナー ¥6,800、メガブレイブ ¥6,600、アビスアイ ¥6,300、'
                 'メガシンフォニア ¥6,200、ストームエメラルダ ¥5,800。パック買取は各10パックから、LINE予約→到着翌日から3営業日以内に振込。'),
    },
    {
        'date': ASOF, 'shop': '買取ひよこ🐣郵送買取店', 'storeId': 'hiyoko', 'game': 'onepiece',
        'title': '郵送買取の買取ひよこを追加（11/30表：OP-05 40,000／OP-01 32,000／EB-02 27,000）',
        'body': ('OP-05 新時代の主役¥40,000、OP-01 ロマンスドーン¥32,000、EB-02 Anime 25th¥27,000、EB-01 ¥20,000、PRB-01 ¥20,000、'
                 'OP-16 決戦の刻¥7,400、OP-14 ¥7,300、OP-15 ¥7,200、OP-18 神の支配¥6,000、OP-17 ¥5,600、EB-05 ¥6,500、'
                 'EB-03 ¥10,300、EB-04 ¥14,300、PRB-02 ¥9,300、HEROINES PRECIOUS BOX¥13,200。'),
    },
    {
        'date': ASOF, 'shop': 'トレカ専門店 リプレイ名古屋大須店', 'storeId': 'replay', 'game': 'pokeca',
        'title': 'リプレイ名古屋大須店を追加（大須・店頭買取／11/30はPSA10買取表のみ）',
        'body': ('名古屋市中区大須3-30-1 中日大須ビル2F、12:00-20:00・不定休、TEL 052-228-3665。'
                 '11/30の買取表はPSA10鑑定品の「超強化買取表」7枚（当日のみ有効・買取受付13:30〜）で、未開封BOX・未鑑定シングルの価格表は出ていないため価格は未収録。'),
    },
    {
        'date': ASOF, 'shop': "PDG Collector's Shop 名古屋駅前店", 'storeId': 'pdg', 'game': 'pokeca',
        'title': 'PDG名古屋駅前店を追加（名駅・PSA/旧裏の買取／未開封BOX表は確認できず）',
        'body': ('名古屋市中村区椿町14-12 セントラルWEST名駅ビル5F、13:00-20:00（買取受付19:30まで）・月曜は15:00開店。'
                 'PSA鑑定品と旧裏・カードeなどのシングル買取が中心。11/30はワンピースPSA10表と遊戯王表のみで、ポケカBOX・未鑑定シングルの表は確認できず価格は未収録。'
                 '買取表に載っていない商品は買取対象外、枚数限定。'),
    },
    {
        'date': ASOF, 'shop': 'Vault名古屋', 'storeId': 'vault', 'game': 'pokeca',
        'title': 'Vault名古屋を追加（大須・PSA買取／全国郵送買取・即日現金）',
        'body': ('名古屋市中区大須3-11-29 ハユネ山田2F、13:00-20:00（受付19:30まで）。PSA鑑定品の買取が中心でGoldin公式パートナー。'
                 '全国郵送買取はLINE（lin.ee/MyGvEhM）で申込。XはPSA10の入荷情報が中心で価格表の画像はなく、公開の「買取状況」シートは査定ステータスのため価格は未収録。'),
    },
]
for x in reversed(new_notices):
    notices.insert(0, x)
d['meta']['notices'] = notices

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('stores now:', len(d['stores']))
