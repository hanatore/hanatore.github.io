#!/usr/bin/env python3
"""トレカマスター大須万松寺通店（@TCG_Master_Osu）の2026-12-01 買取表を data.json に反映する。

出典（原寸画像2枚をダウンロードして1枚ずつ目視照合）:
  https://x.com/TCG_Master_Osu/status/2127592032797687895
  2026-12-01 12:34 JST「12/01更新版 超高額買取WANTED!!」画像2枚
  （1枚目=RR/AR/SR 25枚、2枚目=SR/SAR/MUR 20枚。在庫・状態で価格が変動する旨の注記あり）

同日の他投稿（12:28 EXサポートHR 31枚 / 12:44 剣盾SRサポート32枚 / 12:00〜12:05 ワンピWANTED）も
目視確認したが、ハナトレ！名古屋の登録カード・BOXに該当する商品はなかった。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

URL = 'https://x.com/TCG_Master_Osu/status/2127592032797687895'
ASOF = '2026-12-01'
NOTE = '12/01更新版 超高額買取WANTED（M7 ハドウシーカー）'

# 登録済みカードの code → 買取価格（画像の目視照合値のみ）
prices = {
    '057/078': 200,        # メガルカリオZex RR
    '080/078': 300,        # キュウコン AR
    '081/078': 800,        # カメックス AR
    '085/078': 300,        # リオル AR
    '090/078': 150,        # レジギガス AR
    '093/078': 700,        # メガアブソルZex SR
    '096/078': 1200,       # メガルカリオZex SR
    '098/078': 400,        # メガガブリアスZex SR
    '101/078': 600,        # コルニの本気 SR
    '105/078': 850,        # テレパス超エネルギー SR
    '108/078': 3500,       # メガアブソルZex SAR
    '109/078': 800,        # シンボラーex SAR
    '110/078': 8800,       # メガルカリオZex SAR
    '111/078': 3300,       # メガガブリアスZex SAR
    '112/078': 2200,       # コルニの本気 SAR
    '113/078': 1500,       # マキシの熱血 SAR
    '114/078': 33000,      # メガルカリオZex MUR
}

updated = []
for c in d['cards']:
    code = (c.get('code') or '').replace('M7 ', '').strip()
    code = code.split()[-1] if code else ''
    if c.get('game') != 'pokeca' or code not in prices:
        continue
    price = prices[code]
    offers = [o for o in c.get('offers', [])
              if not (o['storeId'] == 'toremasu' and o.get('type') == 'buy')]
    offers.append({
        'storeId': 'toremasu', 'type': 'buy', 'price': price,
        'asOf': ASOF, 'source': 'actual', 'sourceUrl': URL, 'note': NOTE,
    })
    c['offers'] = offers
    updated.append((c['id'], c['name'], c['code'], price))

assert len(updated) == 17, updated

for s in d['stores']:
    if s['id'] == 'toremasu':
        s['lastChecked'] = ASOF
        s['note'] = ('1Fポケカ・ユニアリ、2Fデュエマ・遊戯王・DB・ワンピ。買取表はXの #トレマス買取表 で毎日更新'
                     '（12/01はポケカ「超高額買取WANTED」画像2枚＝M7ハドウシーカー中心45枚）。')

d['meta']['updatedAt'] = '2026-12-01T13:00:00+09:00'
d['meta']['disclaimer'] = (
    '個人用プロトタイプです。掲載価格は2026-11-27〜12-01に店舗X・各店サイト・集計サイト・お宝創庫グループPOSで'
    '確認した実データのみを収録しています（未確認店舗は空欄）。PSA10は鑑定品の買取価格で、ケース割れ・インクド・'
    '日焼け・旧ラベルなどで減額・返却になることがあります。売る前に必ず各店の最新買取表と店頭査定を確認してください。')

src = d['meta'].get('sources', [])
line = ('トレカマスター大須万松寺通店 X @TCG_Master_Osu 12/01 超高額買取WANTED'
        '（ポケカ=M7ハドウシーカー中心45枚・12/01更新版／'
        'https://x.com/TCG_Master_Osu/status/2127592032797687895）')
src = [x for x in src if not x.startswith('トレカマスター大須万松寺通店 X @TCG_Master_Osu 買取表（2026-11-28/29）')]
if line not in src:
    src.append(line)
d['meta']['sources'] = src

notices = d['meta'].setdefault('notices', [])
notices.insert(0, {
    'date': ASOF,
    'shop': 'トレマス大須（トレカマスター大須万松寺通店）',
    'storeId': 'toremasu',
    'game': 'pokeca',
    'title': 'トレマス大須 12/01更新：ハドウシーカーの買取表を反映（メガルカリオZex MUR ¥33,000）',
    'body': ('12/01更新版の超高額買取WANTED（画像2枚・M7ハドウシーカー中心45枚）から、登録済みの17枚を更新。'
             'メガルカリオZexはMUR ¥33,000／SAR ¥8,800／SR ¥1,200／RR ¥200、'
             'メガガブリアスZex SAR ¥3,300・SR ¥400、メガアブソルZex SAR ¥3,500・SR ¥700、'
             'シンボラーex SAR ¥800、コルニの本気 SAR ¥2,200・SR ¥600、マキシの熱血 SAR ¥1,500、'
             'テレパス超エネルギー SR ¥850、ARはカメックス¥800・キュウコン¥300・リオル¥300・レジギガス¥150。'
             '未開封BOXの買取表は12/01は出ていないため、トレマス大須のBOX価格は引き続き空欄。'),
})

P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
for row in updated:
    print(row)
print('updated', len(updated))
