import json, datetime
P='/workspace/toreca-navi/data.json'
d=json.load(open(P))
TODAY='2026-12-02'
changes=[]

def box(bid):
    for b in d['boxes']:
        if b['id']==bid: return b
    raise KeyError(bid)

def card(cid):
    for c in d['cards']:
        if c['id']==cid: return c
    raise KeyError(cid)

def psa(pid):
    for p in d['psaCards']:
        if p['id']==pid: return p
    raise KeyError(pid)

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

# ---------- シンソク 12/02 ----------
SU='https://shinsoku-tcg.com/yuso-kaitori'
SN='シンソク 12/02 郵送買取価格一覧（状態S・減額なし）'
shin={'hadou':6200,'30th':15600,'megabrave':6000,'infernox':13000,'terastal':14800,'f151':38000,
 'supervolt':25500,'paradise':14500,'blackbolt':20500,'whiteflare':19100,'rocket':19000,'heatwave':16600,
 'munikis':6500,'ninjaspinner':5800,'abysseye':5800,'stormemerald':5800,'megasymphonia':5800,'megadream':9000}
for k,v in shin.items():
    assert set_offer(box(k),'shinsoku',v,TODAY,SN,SU), k
SUO='https://shinsoku-tcg.com/yuso-kaitori/onepiece'
shinop={'op18':5000,'eb03':8400,'eb05':5600,'heroinesprecious':12500,'op17':6600,'op16':7100,
 'eb04':12300,'eb02':20100,'eb01':18700,'op05':38100,'op01':29300,'prb01':17900,'prb02':8700}
for k,v in shinop.items():
    assert set_offer(box(k),'shinsoku',v,TODAY,SN,SUO), k

# シンソク PSA10（12/02 減額なしPSA買取情報）
shpsa={'psa-sk-lillie-397':9000000,'psa-sk-royalmask-085':10000000,'psa-sk-acerola-395':2650000,
 'psa-sk-acerola-056':1400000,'psa-sk-lillie-119':1940000,'psa-sk-guzma-396':300000,
 'psa-sk-mallow-055':140000,'psa-sk-lana-118':180000,'psa-sk-erika-190':149000,'psa-sk-erika-107':44200,
 'psa-lillie-moon':1020000,'psa-alola-friends':505000,'psa-lusamine-120':373000,'psa-lusamine-055':226000,
 'psa-lisia-104':220000,'psa-sightseer-192':214000,'psa-pikachu-279':4600000,
 'psa-mario-pikachu-294':4770000,'psa-luigi-pikachu-296':2460000}
for k,v in shpsa.items():
    assert set_offer(psa(k),'shinsoku',v,TODAY,'シンソク 12/02 PSA10買取（減額なし／郵送可）',SU)

# ---------- 買取ルデヤ 12/02 ----------
RU='https://kaitori-rudeya.com/category/detail/114'
RN='ルデヤ公式 ポケモンカード買取価格表（2026-12-02 10:35現在）'
rud={'hadou':6000,'30th':13200,'megabrave':6000,'infernox':11800,'terastal':12700,'f151':35000,
 'supervolt':20000,'paradise':14500,'blackbolt':17400,'whiteflare':16200,'rocket':16600,'heatwave':13000,
 'munikis':6000,'ninjaspinner':6000,'abysseye':6000,'stormemerald':6000,'megasymphonia':6000,'megadream':7800}
for k,v in rud.items():
    assert set_offer(box(k),'rudeya',v,TODAY,RN,RU), k
RUO='https://kaitori-rudeya.com/category/detail/224'
rudop={'op18':5800,'eb05':5800,'op17':6000,'op16':6200,'eb04':9600,'eb03':8800,'eb02':20700,
 'eb01':15300,'prb02':7500,'prb01':15100,'op05':25000,'op01':31300}
for k,v in rudop.items():
    assert set_offer(box(k),'rudeya',v,TODAY,RN.replace('ポケモンカード','ワンピースカード'),RUO), k

# ---------- ラントゥ 12/02 ----------
TU='https://runto666.com/product-category/card/'
TN='Runto公式HP 買取カート価格（2026-12-02 10:50取得）'
rt={'hadou':(6400,6000),'30th':(15500,14000),'megabrave':(6500,5500),'infernox':(14000,11000),
 'terastal':(15000,13500),'f151':(43000,38000),'supervolt':(26000,18000),'paradise':(15000,12000),
 'blackbolt':(20000,18000),'whiteflare':(18000,16000),'rocket':(18000,16000),'heatwave':(17000,14000),
 'munikis':(7000,6500),'ninjaspinner':(6500,6200),'abysseye':(6500,6000),'stormemerald':(6200,5500),
 'megasymphonia':(6000,5500),'megadream':(10000,9000)}
for k,(s,o) in rt.items():
    b=box(k)
    assert set_offer(b,'runto',s,TODAY,TN,TU,'sealed'), k
    note=TN
    if k=='f151': note=TN+'／シュリンク有は12/02在庫切れ（受付停止）'
    assert set_offer(b,'runto',o,TODAY,note,TU,'opened'), k
TOU='https://runto666.com/product-category/onepiece/'
rtop={'op18':6000,'eb03':10000,'eb05':7000,'op17':6500,'op16':7000,'eb04':13000,'eb02':20000,
 'eb01':15000,'op05':35000,'prb01':18000,'prb02':8000}
for k,v in rtop.items():
    assert set_offer(box(k),'runto',v,TODAY,TN,TOU), k

# ---------- トレカバンク 12/02 ----------
BU='https://store.torecabank.com/mail_buy_list'
BN='トレカバンク郵送買取リスト（2026-12-02 10:36取得）'
tbk={'hadou':6500,'op05':38000,'op01':29500,'eb01':16500,'prb01':20500,'eb02':26000,'prb02':8800}
for k,v in tbk.items():
    assert set_offer(box(k),'torecabank',v,TODAY,BN,BU), k
bpsa={'psa-sk-lillie-397':10100000,'psa-mario-pikachu-294':4976000,'psa-pikachu-279':4889000,
 'psa-sk-acerola-395':2900000,'psa-luigi-pikachu-296':2765000,'psa-sk-lillie-119':2200000,
 'psa-sk-acerola-056':1550000,'psa-lillie-moon':1116000,'psa-sk-lana-118':200000,
 'psa-alola-friends':534000,'psa-lisia-104':248000,'psa-sightseer-192':225000}
for k,v in bpsa.items():
    assert set_offer(psa(k),'torecabank',v,TODAY,BN,BU), k

# ---------- 森森買取 12/02 ----------
MU='https://www.morimori-kaitori.jp/category/0112001'
MN='森森買取 本日の買取価格（2026-12-02 更新）'
mori={'hadou':6300,'abysseye':5600,'ninjaspinner':6800,'munikis':7000,'megadream':10000,
 'infernox':12000,'megasymphonia':5800,'megabrave':6200}
for k,v in mori.items():
    assert set_offer(box(k),'morimori',v,TODAY,MN,MU), k
for pid in ['psa-sk-acerola-056','psa-sk-lillie-119','psa-lillie-moon','psa-rp-vaporeon','psa-rp-jolteon','psa-rp-latias']:
    p=psa(pid)
    for o in p['offers']:
        if o['storeId']=='morimori':
            o['asOf']=TODAY; o['source']='actual'; o['sourceUrl']='https://www.morimori-kaitori.jp/category/2401'
            o['note']='森森買取 本日の買取価格（2026-12-02 更新・据え置き確認）'

json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print('box stores done; changes:',len(changes))
for c in changes: print(c)
