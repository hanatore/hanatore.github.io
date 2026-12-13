# -*- coding: utf-8 -*-
"""2026-12-13 15:35枠（ハナトレ X組定期更新）: 買取ひよこ・買取番長・買取サムライの当日更新を反映。

確認元（2026-12-13 15:35〜15:55 JST）:
  買取ひよこ X 15:11「価格の方だいぶ変更がありましたので、こちらが最新の価格となります。」
    https://x.com/kaitorihiyoko/status/2131995417244221580（引用元＝13:xxの本日の買取価格表）
    https://x.com/kaitorihiyoko/status/2131995494750757153
    添付4枚を pbs.twimg.com name=orig で原寸DL（461x467 / 645x400 / 616x715 / 612x392）→3〜8倍拡大で
    商品名と価格を1件ずつ目視照合。左表はポケカBOX（シュリンク付き/なし併記）、2枚目はその他（未収録）、
    3枚目はワンピBOX、4枚目はホビー（収録外）。
  買取番長 X 14:39「30th CELEBRATION シュリンクあり 規定数のため以降は18500円」
    https://x.com/KaitoriBancho/status/2131987335655149916
  買取番長 X 15:08「ハドウシーカー シュリンクあり 規定数のため以降は6300円」
    https://x.com/KaitoriBancho/status/2131994680699376025
  買取サムライ X 13:59「⚔️12/13本日の買取価格です⚔️」（画像4枚・2026/12/13時点）
    https://x.com/kaitori_samurai/status/2131977375135203682
    画像を原寸DL（994x1648 / 902x1813 / 951x1719 / 1136x1440）→3〜6倍拡大で商品名・シュリンク有無・
    価格を目視照合（ポケモン①＝MEGA/30th、②＝旧弾、③＝ワンピ、④＝DB/UA/遊戯王）。
  買取サムライ X 14:26「下記変更致します🙏 ハドウシーカ6300円」
    https://x.com/kaitori_samurai/status/2131984026181451883（13:59表のハドウ シュリンクあり6,500を6,300へ）
  サムライの15:05〜06「12/13本日のシングルカード買取価格」画像6枚は素体①②③④・旧裏・旧弾BOXで、
  画像内の日付表記は12/4（6枚目は12/9）。ハナトレ収録のシングル51枚（M/SV中心）とは一致なし。
"""
import datetime
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
raw = P.read_text(encoding='utf-8')
d = json.loads(raw)
before = json.loads(raw)

TODAY = '2026-12-13'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()

U_HI = 'https://x.com/kaitorihiyoko/status/2131995417244221580'
U_BN30 = 'https://x.com/KaitoriBancho/status/2131987335655149916'
U_BNHD = 'https://x.com/KaitoriBancho/status/2131994680699376025'
U_SA = 'https://x.com/kaitori_samurai/status/2131977375135203682'
U_SAHD = 'https://x.com/kaitori_samurai/status/2131984026181451883'

NOTE_HI = ('買取ひよこ X 12/13 15:11「価格の方だいぶ変更がありました」の最新価格表（画像4枚を原寸DL→'
           '3〜8倍拡大で商品名と価格を1件ずつ目視照合／BOX単価はシュリンク付き・なしの併記値）')
NOTE_BN = ('買取番長 X 12/13 規定数到達による以降価格の告知'
           '（14:39 30th CELEBRATION シュリンクあり18,500円／15:08 ハドウシーカー シュリンクあり6,300円）')
NOTE_SA = ('買取サムライ X 12/13 13:59「本日の買取価格」表（画像4枚を原寸DL→3〜6倍拡大で商品名・'
           'シュリンク有無・価格を目視照合／2026/12/13時点）')
NOTE_SAHD = ('買取サムライ X 12/13 14:26「下記変更致します ハドウシーカ6300円」'
             '（13:59表のシュリンクあり6,500→6,300）')

# (boxId, cond, newPrice, storeId)
CHANGES = [
    # 買取ひよこ 15:11表
    ('hadou', 'opened', 6100, 'hiyoko'),
    ('30th', 'sealed', 19300, 'hiyoko'),
    ('30th', 'opened', 16200, 'hiyoko'),
    ('stormemerald', 'sealed', 6800, 'hiyoko'),
    ('stormemerald', 'opened', 6000, 'hiyoko'),
    ('abysseye', 'sealed', 7100, 'hiyoko'),
    ('ninjaspinner', 'sealed', 7000, 'hiyoko'),
    ('megadream', 'sealed', 10900, 'hiyoko'),
    ('infernox', 'sealed', 14000, 'hiyoko'),
    ('megasymphonia', 'opened', 6000, 'hiyoko'),
    ('op18', 'sealed', 6000, 'hiyoko'),
    ('op17', 'sealed', 8300, 'hiyoko'),
    ('eb03', 'sealed', 10700, 'hiyoko'),
    # 買取番長 規定数
    ('30th', 'sealed', 18500, 'bancho'),
    ('hadou', 'sealed', 6300, 'bancho'),
    # 買取サムライ 13:59表＋14:26変更
    ('hadou', 'sealed', 6300, 'samurai'),
    ('hadou', 'opened', 5700, 'samurai'),
    ('30th', 'sealed', 18800, 'samurai'),
    ('30th', 'opened', 15000, 'samurai'),
    ('stormemerald', 'sealed', 7000, 'samurai'),
    ('stormemerald', 'opened', 5600, 'samurai'),
    ('ninjaspinner', 'sealed', 6600, 'samurai'),
    ('megabrave', 'sealed', 7500, 'samurai'),
    ('megasymphonia', 'sealed', 7500, 'samurai'),
    ('rocket', 'sealed', 18200, 'samurai'),
    ('terastal', 'sealed', 14000, 'samurai'),
    ('op01', 'sealed', 28000, 'samurai'),
    ('op18', 'sealed', 5900, 'samurai'),
]

# 買取締切（〆切）で比較から外す offer
CLOSED = [('terastal', 'opened', 'samurai')]

URLS = {'hiyoko': U_HI, 'bancho': None, 'samurai': U_SA}
NOTES = {'hiyoko': NOTE_HI, 'bancho': NOTE_BN, 'samurai': NOTE_SA}

changes = []
closed = []
for bid, cond, new, sid in CHANGES:
    box = next(b for b in d['boxes'] if b['id'] == bid)
    offer = next((o for o in box['offers']
                  if o['storeId'] == sid and o.get('type') == 'buy'
                  and (o.get('cond') or 'sealed') == cond), None)
    assert offer is not None, f'{bid} {cond} {sid} offer missing - abort'
    if offer['price'] != new:
        changes.append([box['name'], bid, cond, offer['price'], new, sid])
    else:
        print('NO-CHANGE (already equal):', box['name'], cond, sid, new)
    offer['price'] = new
    offer['asOf'] = TODAY
    offer['source'] = 'actual'
    if sid == 'bancho':
        offer['sourceUrl'] = U_BN30 if bid == '30th' else U_BNHD
        offer['note'] = NOTE_BN
    elif sid == 'samurai':
        offer['sourceUrl'] = U_SAHD if bid == 'hadou' else U_SA
        offer['note'] = NOTE_SAHD if bid == 'hadou' else NOTE_SA
    else:
        offer['sourceUrl'] = U_HI
        offer['note'] = NOTE_HI

for bid, cond, sid in CLOSED:
    box = next(b for b in d['boxes'] if b['id'] == bid)
    keep = []
    for o in box['offers']:
        if (o['storeId'] == sid and o.get('type') == 'buy'
                and (o.get('cond') or 'sealed') == cond):
            closed.append([box['name'], bid, cond, o['price'], sid])
            continue
        keep.append(o)
    box['offers'] = keep

print('changes', len(changes))
for c in changes:
    print('  ', c)
print('closed', len(closed))
for c in closed:
    print('  ', c)

sn = {s['id']: s['short'] for s in d['stores']}


def ranks(doc, bid, cond):
    item = next(b for b in doc['boxes'] if b['id'] == bid)
    offs = [o for o in item['offers'] if o.get('type') == 'buy' and (o.get('cond') or 'sealed') == cond]
    offs.sort(key=lambda o: -o['price'])
    return [(sn[o['storeId']], o['price']) for o in offs]


lines = []
for name, bid, cond, old, new, sid in changes:
    a = ranks(before, bid, cond)
    c = ranks(d, bid, cond)
    ro = 1 + sum(1 for s, p in a if p > old)
    rn = 1 + sum(1 for s, p in c if p > new)
    ties = [s for s, p in c if p == new and s != sn[sid]]
    label = name + ('（シュリンク有）' if cond == 'sealed' else '（シュリンク無）')
    lines.append((sn[sid], label, old, new, ro, rn, len(c), ties))
    print(f'{sn[sid]} {label}: {old:,}->{new:,} rank {ro}->{rn}/{len(c)} ties={ties}')

for name, bid, cond, old, sid in closed:
    a = ranks(before, bid, cond)
    ro = 1 + sum(1 for s, p in a if p > old)
    print(f'CLOSED {sn[sid]} {name}（{cond}）{old:,} was {ro}/{len(a)}')

d['meta']['updatedAt'] = NOW
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
