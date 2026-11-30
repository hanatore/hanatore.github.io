#!/usr/bin/env python3
# 買取EXPO 公式サイト買取価格一覧（最終更新 2026-11-30 13:49 JST）の実データを data.json に反映する。
# 取得元: https://kaitori-expo.com/expo-build/cms/buyback/api.php?action=catalog
# 使い方: python3 tools/apply_expo_1130_1349.py [catalog.json] [--dry]
import json, sys, os
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/workspace/tmp/expo_catalog.json'
DRY = '--dry' in sys.argv
ASOF = '2026-11-30'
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
data['meta']['version'] = '0.4.3'
srcs = data['meta']['sources']
old_line = next((s for s in srcs if s.startswith('買取EXPO 公式サイト')), None)
new_line = (f'買取EXPO 公式サイト 買取価格一覧 最終更新 {updated_label}'
            '（追跡18種のポケカBOXはシュリンク有無、ワンピBOXはOP-01含む11種。'
            'インフェルノX・テラスタルフェスはシュリンク有、EB-05はBOX買取締切）')
if old_line:
    srcs[srcs.index(old_line)] = new_line
else:
    srcs.append(new_line)

notice_p = {
    'date': ASOF, 'shop': '買取EXPO 大須店', 'storeId': 'expo', 'game': 'pokeca',
    'title': '13:49更新：ハドウシーカー6,500へ／インフェルノX・テラスタルフェスはシュリ有が買取締切',
    'body': ('ハドウシーカー シュリ有¥6,500（-¥300）・無¥6,000（-¥500）、30th CELEBRATION ¥14,500／¥14,000、'
             '151 ¥40,000／¥38,000、ブラックボルト ¥21,500（-¥500）、MEGAドリームex ¥10,000（-¥500）、'
             'ムニキスゼロ ¥6,800／¥6,300。インフェルノX・テラスタルフェスのシュリンク有は買取締切（シュリ無のみ受付）。'
             '大須店は本日19:00まで受付中（残枠あり）。'),
}
notice_o = {
    'date': ASOF, 'shop': '買取EXPO 大須店', 'storeId': 'expo', 'game': 'onepiece',
    'title': '13:49更新：OP-01が¥25,000で受付再開／EB-05・OP-05は買取締切',
    'body': ('OP-01 ROMANCE DAWN ¥25,000（10:58時点は締切→再開）、OP-18 ¥6,400、OP-17 ¥6,500（-¥200）、'
             'EB-04 ¥13,200（-¥1,000）、EB-02 ¥20,500（-¥1,000）、EB-01 ¥18,500（-¥1,000）、PRB-01 ¥18,000（-¥1,500）、'
             'PRB-02 ¥9,400（-¥200）。EB-05・OP-05はBOX買取締切。'),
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
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('data.json を更新しました:', now)
