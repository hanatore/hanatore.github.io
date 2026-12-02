import json,re
P='/workspace/toreca-navi/data.json'
d=json.load(open(P))
W='/workspace/work-hanatore/20261202/'
changes=[]
# ---- 晴れる屋2 ----
h=json.load(open(W+'h2.json')); prods=h['products']
def num(code):
    m=re.search(r'(\d{3}/\d{3})',code or ''); return m.group(1) if m else None
count=0; unmatched=[]
for c in d['cards']:
    offs=[o for o in c['offers'] if o['storeId']=='hareruya2' and o['type']=='buy']
    if not offs: continue
    cn=num(c.get('code')); cands=[p for p in prods if p.get('collection_number')==cn]
    base=re.sub(r'(ex|EX|Zex|Z ex)$','',c['name']).replace('（クリスタルタイプ）','')
    pick=[p for p in cands if base[:4] in p['title']]
    if len(pick)!=1:
        unmatched.append((c['id'],len(cands),len(pick))); continue
    new=pick[0]['buy_price']; o=offs[0]
    if o['price']!=new: changes.append(('晴れる屋2',c['name'],o['price'],new))
    o['price']=new; o['asOf']='2026-12-02'; o['source']='actual'
    o['sourceUrl']='https://www.hareruya2.com/pages/buying-list?series_name=mega'
    o['note']='晴れる屋2 公式ポケカ買取リスト（12/02 09:42更新）／'+cn
    count+=1
print('hareruya2 updated',count,'unmatched',unmatched)

# ---- プレイズ（お宝創庫POS） ----
p=json.loads(open(W+'pos_253.js',encoding='utf-8').read()); rows=p['rows']
cnt=0; miss=[]
for c in d['cards']:
    offs=[o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type']=='buy']
    if not offs: continue
    note0=offs[0].get('note','')
    m=re.search(r'／(\d{3}/\d{3})',note0); code=m.group(1) if m else None
    name=re.sub(r'(ex|EX|VMAX|V)$','',c['name'])
    cands=[r for r in rows if code and r[10]==code]
    pick=[r for r in cands if name and name in r[0]]
    if len(pick)!=1: miss.append((c['id'],code,len(cands),len(pick))); continue
    for o in offs:
        if o['price']!=pick[0][3]: changes.append(('プレイズ',c['name'],o['price'],pick[0][3]))
        o['price']=pick[0][3]; o['asOf']='2026-12-02'; o['source']='actual'
        o['sourceUrl']='https://www.otakarasouko.com/traca_kaitai/'.replace('kaitai','kaitori')
        o['note']='お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-02 10:21生成）／'+code
    cnt+=1
print('playze cards',cnt,'miss',miss)

# ---- おたちゅう（12/01表・据え置き確認） ----
ot={'hadou':(5500,4500),'30th':(11000,10000),'megabrave':(5500,4000),'infernox':(12000,9000),
 'terastal':(12000,9000),'f151':(35000,25000),'supervolt':(21000,12000),'paradise':(11000,5500),
 'blackbolt':(16000,10000),'whiteflare':(15000,8000),'rocket':(16000,9000),'heatwave':(13000,7500),
 'munikis':(5000,4500),'ninjaspinner':(5500,4500),'abysseye':(5500,4000),'stormemerald':(5500,4500),
 'megasymphonia':(5500,4000),'megadream':(9000,6000)}
OU='https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/'
ON='おたちゅう。ポケカBOX買取表（2026-12-01付・行更新12/01／12/02表は未投稿）'
for bid,(s,o_) in ot.items():
    b=next(x for x in d['boxes'] if x['id']==bid)
    for o in b['offers']:
        if o['storeId']=='otachu' and o['type']=='buy':
            new=s if (o.get('cond') or 'sealed')=='sealed' else o_
            if o['price']!=new: changes.append(('おたちゅう',b['name'],o['cond'],o['price'],new))
            o['price']=new; o['asOf']='2026-12-01'; o['source']='actual'; o['sourceUrl']=OU; o['note']=ON

json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print('total changes',len(changes))
for c in changes: print(c)
