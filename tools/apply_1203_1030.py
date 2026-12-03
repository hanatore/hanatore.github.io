import json, re
P='/workspace/toreca-navi/data.json'
W='/workspace/work-hanatore/20261203/'
d=json.load(open(P))
TODAY='2026-12-03'
changes=[]

def box(bid):
    for b in d['boxes']:
        if b['id']==bid: return b
    raise KeyError(bid)

def card(cid):
    for c in d['cards']:
        if c['id']==cid: return c
    raise KeyError(cid)

def set_offer(container, storeId, price, asOf, note, url, cond=None):
    for o in container['offers']:
        if o['storeId']==storeId and o['type']=='buy' and (cond is None or (o.get('cond') or 'sealed')==cond):
            if o['price']!=price:
                changes.append((container.get('name') or container.get('id'), storeId, o.get('cond'), o['price'], price))
            o['price']=price; o['asOf']=asOf; o['source']='actual'
            if url: o['sourceUrl']=url
            if note: o['note']=note
            return True
    return False

# ---------- シンソク 12/03 ----------
SU='https://shinsoku-tcg.com/yuso-kaitori'
SN='シンソク 12/03 郵送買取価格一覧（状態S・減額なし）'
shin={'hadou':6700,'30th':16500,'megabrave':6000,'infernox':13000,'terastal':14800,'f151':38000,
 'supervolt':25500,'paradise':14500,'blackbolt':20000,'whiteflare':19000,'rocket':19000,'heatwave':16000,
 'munikis':6500,'ninjaspinner':5800,'abysseye':5800,'stormemerald':6300,'megasymphonia':6000,'megadream':9500}
for k,v in shin.items():
    assert set_offer(box(k),'shinsoku',v,TODAY,SN,SU), k
SUO='https://shinsoku-tcg.com/yuso-kaitori/onepiece'
shinop={'op18':5000,'eb03':8600,'eb05':6500,'op17':6600,'op16':6900,'eb04':12300,'eb02':20100,
 'eb01':18600,'op05':37400,'op01':28700,'prb01':17900,'prb02':8700}
for k,v in shinop.items():
    assert set_offer(box(k),'shinsoku',v,TODAY,SN.replace('ポケカ','ワンピ').replace('ポケモンの',''),SUO), k

# ---------- 買取ルデヤ 12/03 ----------
RU='https://kaitori-rudeya.com/category/detail/114'
RN='ルデヤ公式 ポケモンカード買取価格表（2026-12-03 10:35現在）'
rud={'hadou':6000,'30th':12800,'megabrave':6000,'infernox':11800,'terastal':12700,'f151':35000,
 'supervolt':20000,'paradise':14500,'blackbolt':17400,'whiteflare':16200,'rocket':16600,'heatwave':13000,
 'munikis':6000,'ninjaspinner':6000,'abysseye':6000,'stormemerald':6000,'megasymphonia':6000,'megadream':7800}
for k,v in rud.items():
    assert set_offer(box(k),'rudeya',v,TODAY,RN,RU), k
RUO='https://kaitori-rudeya.com/category/detail/224'
rudop={'op18':5800,'eb05':5800,'op17':6000,'op16':6200,'eb04':9600,'eb03':8800,'eb02':20700,
 'eb01':15300,'prb02':7500,'prb01':15100,'op05':25000,'op01':31300}
for k,v in rudop.items():
    assert set_offer(box(k),'rudeya',v,TODAY,RN.replace('ポケモンカード','ワンピースカード'),RUO), k

# ---------- ラントゥ 12/03 ----------
TU='https://runto666.com/product-category/card/'
TN='Runto公式HP 買取カート価格（2026-12-03 10:52取得・シュリンク有/無）'
rt={'hadou':(6800,6300),'30th':(16000,15000),'megabrave':(6500,6000),'infernox':(14000,11000),
 'terastal':(15000,13500),'f151':(43000,38000),'supervolt':(23000,18000),'paradise':(15000,12000),
 'blackbolt':(20000,18000),'whiteflare':(18000,16000),'rocket':(18000,14000),'heatwave':(16000,12000),
 'munikis':(7000,6500),'ninjaspinner':(6500,6200),'abysseye':(6500,6200),'stormemerald':(6500,6200),
 'megasymphonia':(6000,5700),'megadream':(9800,8500)}
for k,(s,o_) in rt.items():
    b=box(k)
    note=TN
    if k=='hadou': note=TN+'（シュリ有6,800は在庫切れ・受付停止）'
    if k=='f151': note=TN+'（シュリ有43,000は在庫切れ・受付停止）'
    assert set_offer(b,'runto',s,TODAY,note,TU,'sealed'), k
    assert set_offer(b,'runto',o_,TODAY,note,TU,'opened'), k

# ---------- 森森買取 12/03 ----------
MU='https://www.morimori-kaitori.jp/category/0112001'
MN='森森買取 本日の買取価格（2026-12-03 更新／商品検索で確認）'
mori={'hadou':6100,'30th':15300,'megabrave':6500,'infernox':12000,'terastal':14800,'f151':37500,
 'supervolt':26000,'blackbolt':15000,'whiteflare':14000,'rocket':16000,'heatwave':16600,
 'munikis':7000,'ninjaspinner':6500,'abysseye':5600,'stormemerald':6500,'megasymphonia':6000}
for k,v in mori.items():
    note=MN
    if k=='blackbolt': note=MN+'（通常BOX。デラックスBOXは21,000）'
    if k=='whiteflare': note=MN+'（通常BOX。デラックスBOXは19,000）'
    assert set_offer(box(k),'morimori',v,TODAY,note,MU), k

# ---------- トレカバンク 12/03（ハドウ据え置き確認） ----------
BU='https://store.torecabank.com/mail_buy_list'
set_offer(box('hadou'),'torecabank',6500,TODAY,'トレカバンク郵送買取リスト（2026-12-03 10:40取得・残り140点）',BU)

# ---------- 晴れる屋2 シングル 12/03 ----------
h=json.load(open(W+'h2.json')); prods=h['products']
def num(code):
    m=re.search(r'(\d{3}/\d{3})',code or ''); return m.group(1) if m else None
HR='https://www.hareruya2.com/pages/buying-list?series_name=mega'
hcount=0; hun=[]
for c in d['cards']:
    offs=[o for o in c['offers'] if o['storeId']=='hareruya2' and o['type']=='buy']
    if not offs: continue
    cn=num(c.get('code')); cands=[p for p in prods if p.get('collection_number')==cn]
    base=re.sub(r'(ex|EX|Zex|Z ex)$','',c['name']).replace('（クリスタルタイプ）','')
    pick=[p for p in cands if base[:4] in p['title']]
    if len(pick)!=1:
        hun.append((c['id'],cn)); continue
    new=pick[0]['buy_price']; o=offs[0]
    if o['price']!=new: changes.append((c['name'],'hareruya2',o['price'],new))
    o['price']=new; o['asOf']=TODAY; o['source']='actual'; o['sourceUrl']=HR
    o['note']='晴れる屋2 公式ポケカ買取リスト（'+h.get('date','2026/12/03 09:41')+'更新）／'+cn
    hcount+=1
print('hareruya2 cards',hcount,'unmatched',hun)

# ---------- プレイズ（お宝創庫POS）12/03 ----------
p=json.loads(open(W+'pos_253.js',encoding='utf-8').read()); rows=p['rows']
def norm(s): return re.sub(r'[\s　]','',s).replace('ex','').replace('EX','')
PU='https://www.otakarasouko.com/traca_kaitori/'
pcnt=0; pmiss=[]
for c in d['cards']:
    offs=[o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type']=='buy']
    if not offs: continue
    note0=offs[0].get('note','')
    m=re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})',note0) or re.search(r'／(\d{3}/\d{3})',note0)
    code=m.group(m.lastindex) if m else None
    name=norm(c['name'])
    cands=[r for r in rows if code and r[10]==code]
    pick=[r for r in cands if name and name in norm(r[0])]
    if len(pick)!=1:
        pmiss.append((c['id'],code)); continue
    for o in offs:
        if o['price']!=pick[0][3]: changes.append((c['name'],'playze',o['price'],pick[0][3]))
        o['price']=pick[0][3]; o['asOf']=TODAY; o['source']='actual'; o['sourceUrl']=PU
        o['note']='お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-03 10:22生成）／'+code
    pcnt+=1
print('playze cards',pcnt,'miss',pmiss)

json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print('total changes',len(changes))
for c in changes: print(' ',c)
