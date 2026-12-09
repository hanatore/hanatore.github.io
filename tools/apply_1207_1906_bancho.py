# -*- coding: utf-8 -*-
"""2026-12-07 19:30枠: 買取番長の19:06 緊急買取ポストを反映。

根拠（X 実ポスト・xsearchで本文を確認）:
  https://x.com/KaitoriBancho/status/2129880175177560417
  2026-12-07 19:06 JST（2026-12-07T10:06:19Z）
  「🚨🚨🚨緊急買取🚨🚨🚨 30th CELEBRATION シュリンク 無し
    閉店まで残り1時間半ほどですが、50BOX限定で高価買取致します‼️
    30th CELEBRATION シュリ なし 16500円 … 50boxまでこちらの金額で買取致します‼️」

反映:
  - boxes[30th].offers[bancho/opened]  16,000 → 16,500
  - boxes[30th].offers[bancho/sealed]   17,200 据え置き（今回のポストはシュリ無しのみ）
  - 買取番長店舗メモの同日表記（30th 17,200／16,000）を今回の緊急価格に合わせる
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-07'
SLOT = '12/07 19:06'
NOW = '2026-12-07T19:34:00+09:00'
URL = 'https://x.com/KaitoriBancho/status/2129880175177560417'

NOTE_OPENED = ('買取番長 X 12/07 19:06 緊急買取（30th CELEBRATION シュリンク無し 16,000→16,500・'
               '50BOX限定・閉店20:30まで）')
NOTE_SEALED_OLD = '買取番長 X 12/07 14:09 30th CELEBRATION買取（17,000→17,200・規定数集まり次第終了）'

changes = []
box30 = next(b for b in d['boxes'] if b['id'] == '30th')
found = {'opened': False, 'sealed': False}
for o in box30['offers']:
    if o.get('storeId') != 'bancho':
        continue
    if o['cond'] == 'opened':
        found['opened'] = True
        if o['price'] != 16500:
            changes.append(('30th CELEBRATION シュリ無し', o['price'], 16500))
        o['price'] = 16500
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = URL
        o['note'] = NOTE_OPENED
    elif o['cond'] == 'sealed':
        found['sealed'] = True
        # シュリンク有は今回のポストに記載がないため価格・出典とも据え置き
        if o['price'] != 17200:
            raise SystemExit(f'unexpected sealed price: {o["price"]}')
        if o.get('note') != NOTE_SEALED_OLD:
            print('sealed note differs (left as is):', o.get('note'))
if not all(found.values()):
    raise SystemExit(f'bancho offers missing: {found}')

for s in d['stores']:
    if s['id'] != 'bancho':
        continue
    s['lastChecked'] = TODAY
    old = '30th CELEBRATION 17,200／16,000'
    if old not in s['note']:
        raise SystemExit('store note anchor not found')
    s['note'] = s['note'].replace(old, '30th CELEBRATION 17,200／16,500')
    s['note'] = s['note'].rstrip() + (
        ' 12/07 19:06に30th CELEBRATION シュリンク無しを16,000→16,500円へ緊急買取'
        '（50BOX限定・閉店20:30まで、店頭持ち込み）。シュリンク有17,200は据え置き。')

N = {
    'id': 'notice-1207-1906-bancho',
    'date': SLOT,
    'shop': '買取番長',
    'storeId': 'bancho',
    'game': 'pokeca',
    'title': '買取番長 19:06緊急買取：30th CELEBRATION シュリ無し16,500円（50BOX限定）',
    'body': ('買取番長が本日19:06に緊急買取を告知しました。30th CELEBRATION シュリンク無しが'
             '16,000→16,500円にアップ（50BOXまで・閉店20:30まで）。シュリンク有は17,200円のままです。'
             '名古屋市北区清水の店頭持ち込みのみ・現金買取で、規定数に達し次第終了します。'
             '（X: @KaitoriBancho 12/07 19:06）'),
}

d['meta']['notices'].insert(0, N)
d['notices'].insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    '買取番長 X 緊急買取ポスト 2026-12-07 19:06 JST（30th CELEBRATION シュリンク無し 16,500円・'
    '50BOX限定・閉店まで／https://x.com/KaitoriBancho/status/2129880175177560417）')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print('updatedAt', d['meta']['updatedAt'])
print('changes', len(changes))
for c in changes:
    print('  ', c)
