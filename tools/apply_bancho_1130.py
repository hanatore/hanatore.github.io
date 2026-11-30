#!/usr/bin/env python3
"""買取番長（@KaitoriBancho）の2026-11-30買取表を data.json に反映する。
出典:
  ポケカ買取表 https://x.com/KaitoriBancho/status/2127268945325588777 （2026-11-30 14:10 JST投稿・画像3枚）
  30th CELEBRATION https://x.com/KaitoriBancho/status/2127269132844580944 （同日14:10投稿）
  ワンピース買取表 https://x.com/KaitoriBancho/status/2127268299197338047 （同日14:07投稿・画像3枚）
  強化買取OP-17 https://x.com/KaitoriBancho/status/2127268399449571641 （同日14:08投稿）
画像は原寸DL（?name=orig）して1件ずつ目視照合した（上=シュリンク有／下=シュリンク無、ワンピは上=BOX(テープ付き)／下=カートン）。
"""
import json, pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

PK_URL = 'https://x.com/KaitoriBancho/status/2127268945325588777'
TH_URL = 'https://x.com/KaitoriBancho/status/2127269132844580944'
OP_URL = 'https://x.com/KaitoriBancho/status/2127268299197338047'
ASOF = '2026-11-30'
PK_NOTE = '11/30 14:10 ポケカ買取表（上=シュリンク有／下=シュリンク無）'
OP_NOTE = '11/30 14:07 ワンピ買取表（BOX・テープ付き）'

# box_id: (sealed, opened or None, url, note)
bancho = {
    'hadou': (6500, 6000, PK_URL, '11/30 14:10 ポケカ買取表（11/29 17:45の¥6,500／¥6,000を据え置き）'),
    '30th': (15200, 14200, TH_URL, '11/30 14:10投稿（前日はシュリ有¥15,500／無¥14,500）'),
    'megabrave': (6500, None, PK_URL, PK_NOTE + '・シュリンク無は買取不可（表で×）'),
    'infernox': (14000, 9000, PK_URL, PK_NOTE),
    'stormemerald': (6400, 5400, PK_URL, PK_NOTE),
    'abysseye': (6200, 5500, PK_URL, PK_NOTE),
    'ninjaspinner': (6800, 6200, PK_URL, PK_NOTE),
    'munikis': (7000, 6500, PK_URL, PK_NOTE),
    'megasymphonia': (6000, None, PK_URL, PK_NOTE + '・シュリンク無は買取不可（表で×）'),
    'supervolt': (26000, 16000, PK_URL, PK_NOTE),
    'paradise': (14500, 10000, PK_URL, PK_NOTE),
    'megadream': (9800, 9400, PK_URL, PK_NOTE),
    'blackbolt': (21000, 16000, PK_URL, PK_NOTE),
    'whiteflare': (21000, 15000, PK_URL, PK_NOTE),
    'heatwave': (17200, 12000, PK_URL, PK_NOTE),
    'rocket': (20800, 17000, PK_URL, PK_NOTE),
    'terastal': (15000, 13500, PK_URL, PK_NOTE),
    'op18': (6400, None, OP_URL, '11/30 14:07 ワンピ買取表（前日¥6,500から-¥100・カートン¥78,000）'),
    'op17': (6800, None, OP_URL, '11/30 14:07 ワンピ買取表（前日¥7,000から-¥200・カートン¥82,000）'),
    'op16': (8000, None, OP_URL, OP_NOTE + '・カートン¥96,000'),
    'op01': (30000, None, OP_URL, OP_NOTE + '・カートン¥365,000'),
    'op05': (38000, None, OP_URL, OP_NOTE + '・カートン¥460,000'),
    'eb02': (20500, None, OP_URL, OP_NOTE + '・カートン¥246,000'),
    'eb03': (10200, None, OP_URL, OP_NOTE + '・カートン¥124,000'),
    'eb04': (12000, None, OP_URL, OP_NOTE + '・カートン¥145,000'),
    'eb05': (7000, None, OP_URL, OP_NOTE + '・カートン¥85,000'),
    'prb01': (18500, None, OP_URL, OP_NOTE + '・カートン¥187,000'),
    'prb02': (9400, None, OP_URL, OP_NOTE + '・カートン¥188,000'),
}

boxes = {b['id']: b for b in d['boxes']}
for box_id, (sealed, opened, url, note) in bancho.items():
    b = boxes.get(box_id)
    if not b:
        print('missing box', box_id)
        continue
    offers = [o for o in b.get('offers', []) if not (o['storeId'] == 'bancho' and o.get('type') == 'buy')]
    offers.append({'storeId': 'bancho', 'type': 'buy', 'cond': 'sealed', 'price': sealed,
                   'asOf': ASOF, 'source': 'actual', 'sourceUrl': url, 'note': note})
    if opened is not None:
        offers.append({'storeId': 'bancho', 'type': 'buy', 'cond': 'opened', 'price': opened,
                       'asOf': ASOF, 'source': 'actual', 'sourceUrl': url, 'note': note})
    b['offers'] = offers

for s in d['stores']:
    if s['id'] == 'bancho':
        s['lastChecked'] = ASOF
        s['note'] = ('持ち込みのみ・現金買取（振込希望は当日入金対応）。BOX買取価格をXで日次更新、規定数で価格変更。'
                     '店舗前に駐車場2台。再シュリンク品は通報対象。'
                     '11/30投稿：AR/CHR保証¥180（MEGAシリーズ除く・同一カード30枚まで）、PSA10（AR/CHR）¥4,000／PSA9 ¥2,000。')

d['meta']['updatedAt'] = '2026-11-30T15:25:00+09:00'

src = d['meta'].get('sources', [])
line = ('買取番長 X @KaitoriBancho 11/30買取表（ポケカ画像3枚・ワンピ画像3枚・30th CELEBRATION・OP-17強化買取、'
        'https://x.com/KaitoriBancho/status/2127268945325588777）')
if line not in src:
    src = [x for x in src if not x.startswith('買取番長 X @KaitoriBancho 11/29')]
    src.append(line)
d['meta']['sources'] = src

notices = d['meta']['notices']
new_notices = [
    {
        'date': '2026-11-30',
        'shop': '買取番長',
        'storeId': 'bancho',
        'game': 'pokeca',
        'title': '11/30買取表：30th CELEBRATION 15,200／14,200（-300）・ハドウシーカーは据え置き6,500／6,000',
        'body': ('30th CELEBRATION シュリ有¥15,200・無¥14,200（前日¥15,500／¥14,500から-¥300）、ハドウシーカー ¥6,500／¥6,000（据え置き）、'
                 'ストームエメラルダ ¥6,400／¥5,400、アビスアイ ¥6,200／¥5,500、ニンジャスピナー ¥6,800／¥6,200、ムニキスゼロ ¥7,000／¥6,500、'
                 'インフェルノX ¥14,000／¥9,000、メガブレイブ ¥6,500（シュリ無は買取不可）、メガシンフォニア ¥6,000（シュリ無不可）、'
                 '超電ブレイカー ¥26,000／¥16,000、楽園ドラゴーナ ¥14,500／¥10,000、メガドリームex ¥9,800／¥9,400、'
                 'ブラックボルト ¥21,000／¥16,000、ホワイトフレア ¥21,000／¥15,000、熱風のアリーナ ¥17,200／¥12,000、'
                 'ロケット団の栄光 ¥20,800／¥17,000、テラスタルフェスex ¥15,000／¥13,500。151 BOXは表になし。'
                 '30th関連：FUTURISTIC BOX ¥43,000、エーフィ&ブラッキー プレミアムデッキセット ¥8,000、9種セット ¥10,800。営業14:30-20:30。'),
    },
    {
        'date': '2026-11-30',
        'shop': '買取番長',
        'storeId': 'bancho',
        'game': 'onepiece',
        'title': '11/30買取表：OP-18 6,400（-100）／OP-17 6,800（-200）／OP-05 38,000・OP-01 30,000',
        'body': ('テープ付きBOX：OP-18 神の支配 ¥6,400（-¥100）、OP-17 世界最強の戦士 ¥6,800（-¥200・強化買取ポストも同額）、'
                 'OP-16 決戦の刻 ¥8,000、OP-01 ロマンスドーン ¥30,000、OP-05 新時代の主役 ¥38,000、'
                 'EB-02 Anime 25th ¥20,500、EB-03 Heroines Edition ¥10,200、EB-04 EGGHEAD CRISIS ¥12,000、'
                 'EB-05 Heroines vol.2 ¥7,000、PRB-01 THE BEST ¥18,500、PRB-02 THE BEST vol.2 ¥9,400。'
                 'カートンはOP-05 ¥460,000／OP-01 ¥365,000／EB-02 ¥246,000など。'),
    },
]
for n in reversed(new_notices):
    notices.insert(0, n)
d['meta']['notices'] = notices

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('bancho boxes updated:', len(bancho))
