# -*- coding: utf-8 -*-
"""2026-12-08 16:05枠: 買取ひよこ（15:13）とトレカキャンプ買取（15:43）のX投稿を反映。

買取ひよこ X @kaitorihiyoko 12/08 15:13 JST
  https://x.com/kaitorihiyoko/status/2130183855399407748
  【BOX】30th CELEBRATION 18,200／ストームエメラルダ・メガブレイブ 各7,200／メガシンフォニア 6,700
  【パック】30th 340／ストームエメラルダ 100／アビスアイ 120／インフェルノ 170／
           メガブレイブ・メガシンフォニア 各100
  → 単価のみのBOXはシュリンクあり（sealed）として反映。シュリンク無の価格は投稿になし＝据え置き。

トレカキャンプ買取 X @Torecacamp_buy 12/08 15:43 JST
  https://x.com/Torecacamp_buy/status/2130191589482111255
  ハドウシーカー MUR メガルカリオZex 35,000／SAR メガルカリオZex 10,000・メガアブソルZex 4,000・
  メガガブリアスZex 4,000・シンボラーex 1,000・コルニの本気 2,000・マキシの熱血 1,700／
  SR メガルカリオZex 1,800・コルニの本気 900・テレパス超エネルギー 700・メガアブソルZex 600・
  メガガブリアスZex 600・シンボラーex 200・ジュカインex 200・フローゼルex 200・メガキラフロルex 200・
  トゲデマルex 200・ポケギア3.0 300・きずなのタスキ 20・レポーター 200・ファイトアリーナ 100／
  SR シャドー悪エネルギー 30・マグネット鋼エネルギー 200
  → 既収録の12枚を12/08価格に更新。未収録SRのうち、既存カード構成（SRは¥600以上のみ収録・全51枚が画像あり）
     に合わせて¥300以下の11枚（ジュカインex・フローゼルex・シンボラーex・メガキラフロルex・トゲデマルex・
     ポケギア3.0・きずなのタスキ・レポーター・ファイトアリーナ・シャドー悪エネルギー・マグネット鋼エネルギー）
     は追加しない。
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-08'
NOW = '2026-12-08T16:10:00+09:00'
U_HI = 'https://x.com/kaitorihiyoko/status/2130183855399407748'
U_TC = 'https://x.com/Torecacamp_buy/status/2130191589482111255'

# ---- 1. 買取ひよこ BOX（sealed）----
hiyoko_boxes = {
    '30th': 18200,
    'stormemerald': 7200,
    'megabrave': 7200,
    'megasymphonia': 6700,
}
NOTE_HI = '買取ひよこ X 12/08 15:13 ポケカ買取価格更新（BOX・パック／単価のみ＝シュリンクあり）'

box_changes = []
touched = set()
for b in d['boxes']:
    bid = b['id']
    if bid not in hiyoko_boxes:
        continue
    hit = False
    for o in b['offers']:
        if o.get('storeId') != 'hiyoko' or o.get('cond') != 'sealed':
            continue
        new = hiyoko_boxes[bid]
        if o['price'] != new:
            box_changes.append((b['name'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['sourceUrl'] = U_HI
        o['note'] = NOTE_HI
        hit = True
    if not hit:
        raise SystemExit(f'hiyoko sealed offer missing: {bid}')
    touched.add(bid)
missing = set(hiyoko_boxes) - touched
if missing:
    raise SystemExit(f'boxes without hiyoko offer: {sorted(missing)}')

# ---- 2. トレカキャンプ ハドウシーカー シングル（買取）----
torecamp_cards = {
    'mega-lucario-mur': 35000,
    'mega-lucario-sar': 10000,
    'mega-absol-sar': 4000,
    'mega-garchomp-sar': 4000,
    'koruni-sar': 2000,
    'maxi-sar': 1700,
    'symbola-sar': 1000,
    'mega-lucario-sr': 1800,
    'koruni-sr': 900,
    'telepath-energy-sr': 700,
    'mega-absol-sr': 600,
    'mega-garchomp-sr': 600,
}
NOTE_TC = 'トレカキャンプ X 12/08 15:43 ハドウシーカー買取情報（MUR/SR/SAR・状態A）'

card_changes = []
seen = set()
for c in d['cards']:
    cid = c['id']
    if cid not in torecamp_cards:
        continue
    hit = False
    for o in c['offers']:
        if o.get('storeId') != 'torecamp' or o.get('type') != 'buy':
            continue
        new = torecamp_cards[cid]
        if o['price'] != new:
            card_changes.append((c['name'], c['rarity'], o['price'], new))
        o['price'] = new
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = U_TC
        o['note'] = NOTE_TC
        hit = True
    if not hit:
        raise SystemExit(f'torecamp buy offer missing: {cid}')
    seen.add(cid)
missing = set(torecamp_cards) - seen
if missing:
    raise SystemExit(f'cards without toreccamp buy offer: {sorted(missing)}')

# ---- 3. 店舗メタ ----
for s in d['stores']:
    if s['id'] == 'hiyoko':
        s['lastChecked'] = TODAY
        s['note'] = ('郵送買取専門（店頭なし・全国対応）。公式LINEで「予約」と商品名・数量・価格を送り、'
                     '予約番号の返信後に発送する方式。商品到着の翌日から3営業日以内に振込（平均1.2日実績）。'
                     'パック買取は各10パックから。12/08は15:13にBOX・パックの価格更新を投稿'
                     '（30th CELEBRATION 18,200・パック340、ストームエメラルダ／メガブレイブ 各7,200・パック100、'
                     'メガシンフォニア 6,700、アビスアイ パック120、インフェルノ パック170）。'
                     '単価のみのBOXはシュリンクありの価格で、シュリンク無の価格は投稿にないため直近値を維持。'
                     '投稿にないBOX（ハドウシーカー6,700／6,100 等）は12/06・12/05の値を維持しています。')
    if s['id'] == 'torecamp':
        s['lastChecked'] = TODAY
        s['note'] = ('ポケカ専門。状態A〜Cの在庫価格をサイトで確認できる。買取価格はXの買取アカウント'
                     '（@Torecacamp_buy）。12/08 15:43に最新弾ハドウシーカーの買取を投稿し、12/01版から'
                     'MUR メガルカリオZex 37,000→35,000、SAR メガルカリオZex 9,000→10,000、'
                     'SAR コルニの本気 2,600→2,000、SAR マキシの熱血 2,000→1,700、'
                     'SR テレパス超エネルギー 900→700、SR メガルカリオZex 1,500→1,800、'
                     'SR コルニの本気 800→900 等に更新（状態A）。同日11:30にはPSA10買取表も更新'
                     '（当アプリはトレカキャンプのPSA10データ未収録）。')

# ---- 4. お知らせ（日付の新しい順を保って挿入）----
HI_N = {
    'id': 'notice-1208-1513-hiyoko',
    'date': '12/08 15:13',
    'shop': '買取ひよこ🐣（郵送）',
    'storeId': 'hiyoko',
    'game': 'pokeca',
    'title': 'ひよこ 30th CELEBRATION 18,200・ストームエメラルダ/メガブレイブ 7,200で単独トップ',
    'body': ('15:13の価格更新ポストを反映しました。値上げ＝30th CELEBRATION シュリンクあり '
             '17,700→18,200円（シンソク18,000を抜いて単独トップ）、ストームエメラルダ 6,300→7,200円・'
             'メガブレイブ 6,300→7,200円（どちらもシンソク7,000／6,800を抜いて単独トップ）、'
             'メガシンフォニア 5,800→6,700円（買取EXPO・シンソク6,500を抜いて単独トップ）。'
             'パックは30th 340円、ストームエメラルダ100円、アビスアイ120円、インフェルノ170円、'
             'メガブレイブ・メガシンフォニア 各100円（各10パックから）。'
             '投稿にないBOXは直近の値を維持し、ハドウシーカーは6,700／6,100円のまま（シンソク6,800が最高）。'
             'シュリンク無の価格は今回の投稿になく、30th シュリンク無は16,300円のままです。'
             '郵送買取はLINE予約→到着翌日から3営業日以内に振込。'),
}
TC_N = {
    'id': 'notice-1208-1543-torecamp',
    'date': '12/08 15:43',
    'shop': 'トレカキャンプ 大須店',
    'storeId': 'torecamp',
    'game': 'pokeca',
    'title': 'トレキャン ハドウシーカー買取更新：MUR 35,000・SARメガルカリオZ 10,000、コルニSARは2,000に',
    'body': ('15:43の最新弾ハドウシーカー買取ポストを反映しました（状態A）。'
             '値上げ＝SAR メガルカリオZex 9,000→10,000円、SAR メガアブソルZex 3,700→4,000円、'
             'SAR メガガブリアスZex 3,700→4,000円、SR メガルカリオZex 1,500→1,800円、'
             'SR コルニの本気 800→900円。値下げ＝MUR メガルカリオZex 37,000→35,000円、'
             'SAR コルニの本気 2,600→2,000円、SAR マキシの熱血 2,000→1,700円、'
             'SR テレパス超エネルギー 900→700円。シンボラーex SAR 1,000・メガアブソルZex SR 600・'
             'メガガブリアスZex SR 600は据え置き。'
             'この結果、マキシの熱血SARの最高買取はトレカキャンプからフルアヘッド1,900円へ、'
             'テレパス超エネルギーSRはトレカマスター800円へ移り、コルニの本気SRはトレカキャンプ900円が単独トップ、'
             'メガルカリオZex SARは10,000円で竜星の嵐と2位タイ（1位GIRAFULL 12,000円）になりました。'
             '¥300以下のSR 11枚（ジュカインex・フローゼルex・シンボラーex・メガキラフロルex・トゲデマルex・'
             'ポケギア3.0・きずなのタスキ・レポーター・ファイトアリーナ・シャドー悪エネルギー・'
             'マグネット鋼エネルギー）は、既存の収録構成（SRは高値のものだけ・カードは全て画像つき）に'
             '合わせて収録していません。'),
}


def insert_sorted(lst, item):
    """'12/08 16:00' 形式の date で新しい順を保って挿入。"""
    def key(x):
        mm, dd = x['date'].split()[0].split('/')
        hh, mi = x['date'].split()[1].split(':')
        return (int(mm), int(dd), int(hh), int(mi))
    k = key(item)
    pos = 0
    for i, x in enumerate(lst):
        if key(x) > k:
            pos = i + 1
        else:
            break
    lst.insert(pos, item)


insert_sorted(d['notices'], TC_N)
insert_sorted(d['notices'], HI_N)
insert_sorted(d['meta']['notices'], TC_N)
insert_sorted(d['meta']['notices'], HI_N)

# ---- 5. meta ----
d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    'トレカキャンプ買取 X @Torecacamp_buy 12/08 15:43「ハドウシーカー買取情報」'
    '（MUR メガルカリオZex 35,000／SAR メガルカリオZex 10,000・メガアブソルZex 4,000・'
    'メガガブリアスZex 4,000・コルニの本気 2,000・マキシの熱血 1,700・シンボラーex 1,000／'
    'SR メガルカリオZex 1,800・コルニの本気 900・テレパス超エネルギー 700・メガアブソルZex 600・'
    'メガガブリアスZex 600 ほか。既収録12枚を12/08価格へ更新／'
    'https://x.com/Torecacamp_buy/status/2130191589482111255）')
d['meta'].setdefault('sources', []).insert(
    0,
    '買取ひよこ X @kaitorihiyoko 12/08 15:13 ポケカ買取価格更新'
    '（BOX：30th CELEBRATION 18,200・ストームエメラルダ7,200・メガブレイブ7,200・メガシンフォニア6,700／'
    'パック：30th 340・ストームエメラルダ100・アビスアイ120・インフェルノ170・メガブレイブ100・'
    'メガシンフォニア100。BOXは単価のみのためシュリンクありに反映／'
    'https://x.com/kaitorihiyoko/status/2130183855399407748）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('== BOX changes', len(box_changes))
for c in box_changes:
    print('  ', c)
print('== CARD changes', len(card_changes))
for c in card_changes:
    print('  ', c)

# ---- 6. 反映後の各カテゴリ1位を確認 ----
names = {s['id']: s['name'] for s in d['stores']}
print('== sealed top after')
for bid in ['30th', 'stormemerald', 'megabrave', 'megasymphonia', 'hadou']:
    b = [x for x in d['boxes'] if x['id'] == bid][0]
    rows = sorted([o for o in b['offers'] if o['type'] == 'buy' and o.get('cond') == 'sealed'],
                  key=lambda o: -o['price'])
    print(f"   {b['name']}: " + ' / '.join(f"{names[o['storeId']]} {o['price']:,}" for o in rows[:3]))
print('== card top after')
for cid in torecamp_cards:
    c = [x for x in d['cards'] if x['id'] == cid][0]
    rows = sorted([o for o in c['offers'] if o['type'] == 'buy'], key=lambda o: -o['price'])
    print(f"   {c['name']} {c['rarity']}: " + ' / '.join(
        f"{names[o['storeId']]} {o['price']:,}" for o in rows[:3]))
