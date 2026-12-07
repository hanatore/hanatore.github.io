# -*- coding: utf-8 -*-
"""2026-12-07 12:30 シンソク（郵送買取）の最新価格を反映。

実ページ照合: https://shinsoku-tcg.com/yuso-kaitori?type=BOX （ポケカBOX 192件中 人気順40件＋さらに表示）
              https://shinsoku-tcg.com/yuso-kaitori/onepiece?type=BOX （ワンピBOX 25件 すべて表示）
              HEROINES PRECIOUS BOX は種別「その他」→ 検索で12,500円を確認。
HTML内の埋め込みJSON（items[] の postal_purchase_price_s＝状態S価格）と
ブラウザ表示（¥表記）を突き合わせて一致を確認した。
"""
import json
from datetime import datetime, timedelta, timezone

BASE = '/workspace/toreca-navi'
JST = timezone(timedelta(hours=9))
now = datetime.now(JST)
stamp = now.strftime('%H:%M')

# data.json の box id -> 新しい状態S価格（2026-12-07 12:33時点）
new_prices = {
    # ポケカ
    'hadou': 6700,
    '30th': 17500,
    'stormemerald': 6800,
    'abysseye': 6000,
    'ninjaspinner': 5800,
    'munikis': 6400,
    'megadream': 10500,
    'infernox': 13000,
    'megabrave': 6000,
    'megasymphonia': 5800,
    'blackbolt': 20000,
    'whiteflare': 18500,
    'rocket': 19000,
    'heatwave': 16100,
    'terastal': 14600,
    'supervolt': 23600,
    'paradise': 14000,
    'f151': 39000,
    # ワンピース
    'op18': 6000,
    'eb05': 7000,
    'heroinesprecious': 12500,
    'op17': 7000,
    'op16': 7000,
    'eb04': 11000,
    'eb03': 10600,
    'prb02': 8600,
    'eb02': 20100,
    'prb01': 18000,
    'eb01': 17800,
    'op05': 38100,
    'op01': 28600,
}

note_pk = f'シンソク 12/07 {stamp} 郵送買取価格一覧 ポケカBOX（状態S・減額なし／全BOX再取得・実ページ照合）'
note_op = f'シンソク 12/07 {stamp} 郵送買取価格一覧 ワンピBOX（状態S・減額なし／全BOX再取得・実ページ照合）'
note_op_other = f'シンソク 12/07 {stamp} 郵送買取価格一覧 ワンピその他（未開封BOX・状態S／実ページ照合）'

path = f'{BASE}/data.json'
d = json.load(open(path, encoding='utf-8'))

changes = []
touched = set()
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'shinsoku':
            continue
        if b['id'] not in new_prices:
            raise SystemExit(f'unmapped box: {b["id"]}')
        old = o['price']
        new = new_prices[b['id']]
        if old != new:
            changes.append((b['name'], old, new))
        o['price'] = new
        o['asOf'] = now.strftime('%Y-%m-%d')
        o['sourceUrl'] = 'https://shinsoku-tcg.com/yuso-kaitori'
        if b['id'] == 'heroinesprecious':
            o['note'] = note_op_other
        elif b['game'] == 'pokeca':
            o['note'] = note_pk
        else:
            o['note'] = note_op
        touched.add(b['id'])

missing = set(new_prices) - touched
if missing:
    raise SystemExit(f'boxes without shinsoku offer: {sorted(missing)}')

d['meta']['updatedAt'] = now.strftime('%Y-%m-%dT%H:%M:%S+09:00')

src = (
    f'シンソク 公式 郵送買取価格一覧 {now.strftime("%Y-%m-%d")} {stamp} JST'
    '（ポケカBOX 192件・ワンピBOX 25件をtype=BOXで全件取得し、埋め込みJSONの状態S価格と'
    'ブラウザ表示を1件ずつ照合／ハドウシーカー6,700・アビスアイ6,000・MEGAドリームex10,500・'
    '超電ブレイカー23,600・OP18 6,000・OP17/OP16 7,000・EB-04 11,000・PRB-01 18,000・'
    'EB-01 17,800・OP-01 28,600。減額なし・状態S。HEROINES PRECIOUS BOXは種別その他で12,500／'
    'https://shinsoku-tcg.com/yuso-kaitori ・https://shinsoku-tcg.com/yuso-kaitori/onepiece）'
)
d['meta'].setdefault('sources', []).insert(0, src)


def yen(v):
    return f'{v:,}円'


up = [c for c in changes if c[2] > c[1]]
down = [c for c in changes if c[2] < c[1]]
parts = []
if up:
    parts.append('値上げ＝' + '、'.join(f'{n} {yen(o)}→{yen(v)}' for n, o, v in up))
if down:
    parts.append('値下げ＝' + '、'.join(f'{n} {yen(o)}→{yen(v)}' for n, o, v in down))
body = (
    f'ポケカBOX40種・ワンピBOX25種の全価格を公式サイトで取り直し、{len(changes)}件の値動きを反映しました。'
    + '。'.join(parts)
    + '。30th 17,500・ストームエメラルダ6,800・151 39,000・ニンジャスピナー5,800・インフェルノX 13,000・'
      'ブラックボルト20,000・ホワイトフレア18,500・OP-05 38,100・EB-02 20,100は据え置きです。'
      'シンソクは全種「減額なし」で、表示は状態S（シュリンク付き美品）の価格。10万円以上で送料無料・到着日振込・承認時価格保証。'
)
title = 'シンソク 12/07昼の価格：ハドウシーカー6,700・超電ブレイカー23,600へ、OP-18は6,000に'
notice = {
    'id': f'notice-1207-{now.strftime("%H%M")}-shinsoku',
    'storeId': 'shinsoku',
    'store': 'シンソク（郵送）',
    'date': f'12/07 {stamp}',
    'title': title,
    'body': body,
}
d['notices'].insert(0, notice)

json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

print('updatedAt', d['meta']['updatedAt'])
print('changed', len(changes))
for n, o, v in changes:
    print(f'  {n}: {o} -> {v} ({v - o:+d})')
