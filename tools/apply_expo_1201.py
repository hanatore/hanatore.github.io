#!/usr/bin/env python3
# 買取EXPO 公式サイト買取価格一覧（最終更新 2026-12-01 13:10 JST）の実データを data.json に反映する。
# 取得元: https://kaitori-expo.com/expo-build/cms/buyback/api.php?action=catalog
# 使い方: python3 tools/apply_expo_1201.py [catalog.json] [--dry]
import json, sys, os
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/workspace/tmp/expo_catalog.json'
DRY = '--dry' in sys.argv
ASOF = '2026-12-01'
SRC = 'https://kaitori-expo.com/expo-build/cms/buyback/'
JST = timezone(timedelta(hours=9))

# data.json の id -> EXPO の BOX 商品名（シュリンク有の行の名前）
BOX_MAP = {
    'hadou': 'ハドウシーカー',
    '30th': '30th CELEBRATION',
    'megabrave': 'メガブレイブ',
    'infernox': 'インフェルノX',
    'terastal': 'テラスタルフェス',
    'f151': 'ポケモン151',
    'supervolt': '超電ブレイカー',
    'paradise': '楽園ドラゴーナ',
    'blackbolt': 'ブラックボルト',
    'whiteflare': 'ホワイトフレア',
    'rocket': 'ロケット団の栄光',
    'heatwave': '熱風のアリーナ',
    'munikis': 'ムニキスゼロ',
    'ninjaspinner': 'ニンジャスピナー',
    'abysseye': 'アビスアイ',
    'stormemerald': 'ストームエメラルダ',
    'megasymphonia': 'メガシンフォニア',
    'megadream': 'MEGAドリームex',
    'op18': 'OP-18 神の支配 box',
    'eb03': 'EB-03 Heroines Edition box',
    'eb05': 'EB-05 Heroines Edition Vol.2 box',
    'op17': 'OP-17 世界最強の戦士 box',
    'op16': 'OP-16 決戦の刻 box',
    'eb04': 'EB-04 EGGHEAD CRISIS box',
    'eb02': 'EB-02 Anime 25th collection box',
    'eb01': 'EB-01 メモリアルコレクション box',
    'prb01': 'PRB-01 The best  box',
    'prb02': 'PRB-02 THE BEST vol.2 box',
    'op01': 'OP-01 Romance Dawn box',
    'op05': 'OP-05 新時代の主役 box',
}

cat = json.load(open(CAT, encoding='utf-8'))
updated_label = cat.get('updated', '')
by_name = {}
for p in cat['products']:
    if p['kind'] in ('box', 'unsealed'):
        by_name.setdefault(p['name'], p)

data = json.load(open(f'{BASE}/data.json', encoding='utf-8'))
boxes = {b['id']: b for b in data['boxes']}

changes = []
missing = []


def price_of(name):
    p = by_name.get(name)
    if not p:
        return None
    if not p.get('available'):
        return 0  # 買取締切
    return p['price']


for bid, cname in BOX_MAP.items():
    b = boxes.get(bid)
    if not b:
        missing.append(f'{bid}({cname}) は data.json にBOX自体なし')
        continue
    game = b['game']
    pairs = [('sealed', price_of(cname))]
    if game == 'pokeca':
        unsealed_name = {'ポケモン151': '151シュリ無'}.get(cname, cname + 'シュリ無')
        pairs.append(('opened', price_of(unsealed_name)))

    for cond, new in pairs:
        if new is None:
            missing.append(f'{bid} {cond}: EXPO商品名「{cname}」が見つからない')
            continue
        cur = next((o for o in b['offers'] if o['storeId'] == 'expo' and o.get('cond') == cond), None)
        old = cur.get('price') if cur else None
        if new == 0:
            if cur:
                b['offers'].remove(cur)
                changes.append((bid, b['name'], cond, old, '買取締切', '削除'))
            continue
        if cur:
            if old != new:
                cur['price'] = new
                changes.append((bid, b['name'], cond, old, new, '変更'))
            cur['asOf'] = ASOF
            cur['source'] = 'actual'
            cur['sourceUrl'] = SRC
        else:
            b['offers'].append({
                'storeId': 'expo', 'type': 'buy', 'cond': cond,
                'price': new, 'asOf': ASOF, 'source': 'actual', 'sourceUrl': SRC,
            })
            changes.append((bid, b['name'], cond, None, new, '新規'))

now = datetime.now(JST).replace(microsecond=0).isoformat()
data['meta']['updatedAt'] = now
data['meta']['version'] = '0.8.1'
srcs = data['meta']['sources']
old_line = next((s for s in srcs if s.startswith('買取EXPO 公式サイト')), None)
new_line = (f'買取EXPO 公式サイト 買取価格一覧 最終更新 {updated_label}'
            '（追跡18種のポケカBOXはシュリンク有無、ワンピBOXはOP-01含む11種。'
            'テラスタルフェス・ムニキスゼロはシュリンク有が買取締切、インフェルノXはシュリ有が受付再開、'
            'EB-05・OP-05はBOX買取締切）')
if old_line:
    srcs[srcs.index(old_line)] = new_line
else:
    srcs.append(new_line)

notice_p = {
    'date': ASOF, 'shop': '買取EXPO 大須店', 'storeId': 'expo', 'game': 'pokeca',
    'title': '12/01 13:10更新：30th が¥15,500へ／ハドウシーカーは¥6,300に値下げ、インフェルノXは受付再開',
    'body': ('30th CELEBRATION ¥14,500→¥15,500（シュリ無¥14,000）、ハドウシーカー シュリ有¥6,500→¥6,300・無¥6,000、'
             'インフェルノX シュリ有は買取締切→¥14,000で受付再開（無¥12,200）。'
             '151 ¥40,000→¥38,000、ロケット団の栄光 ¥20,500→¥19,000、ホワイトフレア ¥21,000→¥20,000、'
             'ブラックボルト ¥21,500→¥21,000、熱風のアリーナ ¥17,500→¥17,000、楽園ドラゴーナ ¥15,000→¥14,800、'
             'メガブレイブ ¥6,300→¥6,000、メガシンフォニア ¥6,600→¥6,300、ニンジャスピナー ¥7,000→¥6,500は値下げ、'
             'アビスアイ ¥6,000→¥6,200は値上げ。テラスタルフェス・ムニキスゼロはシュリンク有が買取締切（シュリ無のみ受付）。'
             '大須店は本日19:00まで受付中。'),
}
notice_o = {
    'date': ASOF, 'shop': '買取EXPO 大須店', 'storeId': 'expo', 'game': 'onepiece',
    'title': '12/01 13:10更新：OP-16が¥7,200に値下げ／OP-05・EB-05は買取締切のまま',
    'body': ('OP-16 決戦の刻 ¥8,000→¥7,200、PRB-02 ¥9,400→¥8,500、EB-02 ¥20,500→¥20,000、'
             'EB-04 ¥13,200→¥13,000、PRB-01 ¥18,000→¥17,500、OP-18 ¥6,400→¥6,300は値下げ、'
             'OP-17 ¥6,500→¥6,600は値上げ。OP-01 ¥25,000・EB-01 ¥18,500・EB-03 ¥9,800は据え置き。'
             'OP-05・EB-05はBOX買取締切。'),
}
data['meta']['notices'] = [notice_p, notice_o] + data['meta']['notices']
next(s for s in data['stores'] if s['id'] == 'expo')['lastChecked'] = ASOF

print('=== 変更点（EXPO 大須店） ===')
for bid, name, cond, old, new, kind in changes:
    print(f'{kind:4} {bid:14} {name[:22]:24} {cond:6} {old} -> {new}')
print(f'変更 {len(changes)} 件')
if missing:
    print('=== 未反映 / 要確認 ===')
    for m in missing:
        print(' -', m)

if DRY:
    print('(dry run: 書き込みなし)')
else:
    with open(f'{BASE}/data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('data.json を更新しました:', now)
