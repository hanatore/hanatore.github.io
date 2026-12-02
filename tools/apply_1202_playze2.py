import json,re
P='/workspace/toreca-navi/data.json'
d=json.load(open(P))
p=json.loads(open('/workspace/work-hanatore/20261202/pos_253.js',encoding='utf-8').read()); rows=p['rows']
ids=['mega-charizard-x-mur','mega-charizard-y-mur','pikachu-ex-sar','mega-charizard-x-sar','mega-lucario-mur','mega-lucario-sar','mega-absol-sar','mega-garchomp-sar','mega-lucario-sr','mega-absol-sr','mega-garchomp-sr','m6a-lugia']
for cid in ids:
    c=next(x for x in d['cards'] if x['id']==cid)
    offs=[o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type']=='buy']
    if not offs: continue
    note0=offs[0].get('note','')
    m=re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})',note0) or re.search(r'／(\d{3}/\d{3})',note0)
    code=m.group(m.lastindex) if m else None
    name=re.sub(r'(ex|EX|VMAX|V)$','',c['name']).strip()
    rar=c.get('rarity') or ''
    cands=[r for r in rows if (code and r[10]==code) or (not code and name in r[0])]
    pick=[r for r in cands if name in r[0] and (not rar or rar in r[0])]
    if len(pick)!=1:
        print('MISS',cid,code,[(r[0][:40],r[3]) for r in cands][:4]); continue
    for o in offs:
        if o['price']!=pick[0][3]: print('CHG',c['name'],o['storeId'],o['price'],'->',pick[0][3])
        o['price']=pick[0][3]; o['asOf']='2026-12-02'; o['source']='actual'
        o['sourceUrl']='https://www.otakarasouko.com/traca_kaitori/'
        o['note']='お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-02 10:21生成）／'+(code or '')
    print('OK',cid,pick[0][3])
json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
