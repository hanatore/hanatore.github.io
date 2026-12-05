import json, sys

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P))
TODAY = '2026-12-05'
NOW = '2026-12-05T11:05:00+09:00'
URL = 'https://x.com/TCG_Master_Osu/status/2129019030875103644'
NOTE = 'トレマス 12/05更新版 M7ハドウシーカーWANTED（12/05 10:04投稿・画像2枚を原寸で目視照合／数量限定高価買取）'
changes = []

vals = {
    'mega-lucario-sar': 9500, 'mega-absol-sar': 4000, 'mega-garchomp-sar': 4300,
    'koruni-sar': 2500, 'maxi-sar': 1800, 'mega-lucario-sr': 1600,
    'telepath-energy-sr': 800, 'koruni-sr': 700, 'mega-garchomp-sr': 500,
    'blastoise-ar': 900, 'ninetales-ar': 350, 'riolu-ar': 300, 'm7-lucario-rr': 500,
}
unchanged = {'mega-lucario-mur': 42000, 'symbola-sar': 800, 'mega-absol-sr': 700, 'regigigas-ar': 150}
for c in d['cards']:
    if c['id'] in vals:
        o = [x for x in c['offers'] if x['storeId'] == 'toremasu' and x['type'] == 'buy'][0]
        if o['price'] != vals[c['id']]:
            changes.append((c['name'], c['code'], o['price'], vals[c['id']]))
        o['price'] = vals[c['id']]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = URL
        o['note'] = NOTE
    elif c['id'] in unchanged:
        o = [x for x in c['offers'] if x['storeId'] == 'toremasu' and x['type'] == 'buy'][0]
        assert o['price'] == unchanged[c['id']], (c['id'], o['price'])
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = URL
        o['note'] = NOTE

print('changes', len(changes))
for x in changes:
    print('  ', x)

if '--apply' in sys.argv:
    d['meta']['updatedAt'] = NOW
    d['meta']['sources'].insert(0, 'トレカマスター大須万松寺通店 X @TCG_Master_Osu 12/05 10:04「12/05 更新版 超高額買取WANTED」M7ハドウシーカー（画像2枚を原寸DL→絵柄・型番・価格を目視照合：メガルカリオZex MUR 42,000・SAR 9,500・SR 1,600／メガガブリアスZex SAR 4,300・SR 500／メガアブソルZex SAR 4,000・SR 700／コルニの本気SAR 2,500・SR 700／マキシの熱血SAR 1,800／テレパス超エネルギーSR 800／リオルAR 300／カメックスAR 900／キュウコンAR 350／メガルカリオZex RR 500／https://x.com/TCG_Master_Osu/status/2129019030875103644）')
    d['notices'].insert(0, {
        'date': '2026-12-05', 'shop': '朝の10:30組（トレマス M7）', 'game': 'pokeca', 'storeId': 'toremasu',
        'title': '12/05 トレマス M7：メガルカリオZex SAR 9,000→9,500・SR 200→500、リオルAR 250→300へ',
        'body': 'トレカマスター大須万松寺通店が12/05 10:04に投稿した「12/05 更新版 超高額買取WANTED」M7ハドウシーカー表を反映しました（画像2枚を原寸で目視照合）。メガルカリオZex SAR（110/078）9,000→9,500、メガアブソルZex SAR 3,800→4,000、メガガブリアスZex SAR 4,000→4,300、コルニの本気SAR 2,300→2,500、マキシの熱血SAR 1,500→1,800、メガルカリオZex SR（096/078）1,500→1,600、テレパス超エネルギーSR 750→800、コルニの本気SR 600→700、メガガブリアスZex SR 400→500、カメックスAR 800→900、キュウコンAR 300→350、リオルAR 250→300、メガルカリオZex RR（057/078）200→500へ上昇しました。メガルカリオZex MUR 42,000・シンボラーex SAR 800・メガアブソルZex SR 700・レジギガスAR 150は据え置きです。'}
    )
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written')
else:
    print('DRY')
