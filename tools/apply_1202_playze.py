import json,re
P='/workspace/toreca-navi/data.json'
d=json.load(open(P))
p=json.loads(open('/workspace/work-hanatore/20261202/pos_253.js',encoding='utf-8').read()); rows=p['rows']
cnt=0; miss=[]; changes=[]
for c in d['cards']:
    offs=[o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type']=='buy']
    if not offs: continue
    note0=offs[0].get('note','')
    m=re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})',note0) or re.search(r'／(\d{3}/\d{3})',note0)
    code=m.group(m.lastindex) if m else None
    name=re.sub(r'(ex|EX|VMAX|V)$','',c['name'])
    cands=[r for r in rows if code and r[10]==code]
    pick=[r for r in cands if name and name in r[0]]
    if len(pick)!=1:
        miss.append((c['id'],code)); continue
    for o in offs:
        if o['price']!=pick[0][3]: changes.append((c['name'],o['storeId'],o['price'],pick[0][3]))
        o['price']=pick[0][3]; o['asOf']='2026-12-02'; o['source']='actual'
        o['sourceUrl']='https://www.otakarasouko.com/traca_kaitori/'
        o['note']='お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-02 10:21生成）／'+code
    cnt+=1
json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print('cards',cnt,'miss',miss)
print('changes',changes)
