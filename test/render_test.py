import json, re, sys
import quickjs

BASE = '/workspace/toreca-navi'
data = json.load(open(f'{BASE}/data.json', encoding='utf-8'))
app = open(f'{BASE}/app.js', encoding='utf-8').read()

ctx = quickjs.Context()
prelude = r'''
var __els = {};
function __el(id){ if(!__els[id]){ __els[id] = {id:id, innerHTML:'', textContent:'', hidden:false, classList:{toggle:function(){}}, focus:function(){}, querySelector:function(){return null;}}; } return __els[id]; }
var document = {
  getElementById: function(id){ return __el(id); },
  querySelector: function(){ return null; },
  addEventListener: function(){},
  body: { classList: { toggle: function(){} } },
  createElement: function(){ return {style:{}, classList:{add:function(){}}, setAttribute:function(){}, appendChild:function(){}}; },
  getElementByIdRaw: null
};
var window = { scrollTo: function(){}, addEventListener: function(){} };
var history = { state: null, pushState: function(){}, back: function(){} };
var localStorage = (function(){ var m={}; return {getItem:function(k){ return m[k]===undefined?null:m[k]; }, setItem:function(k,v){ m[k]=String(v); }}; })();
var fetch = function(){ throw new Error('no fetch in test'); };
var console = { log: function(){} };
'''
ctx.eval(prelude)
ctx.eval(app)

# inject data and render
ctx.eval('var __DATA__ = JSON.parse(' + __import__('json').dumps(__import__('json').dumps(data)) + ')')
ctx.eval("state.data = __DATA__; loadPrefs(); render();")

# ---- データから期待値を計算（価格は日々の更新で変わるため固定値を書かない） ----
def comma(n):
    return f'{n:,}'

def buy_spread(item, cond=None):
    by = {}
    for o in item['offers']:
        if o['type'] != 'buy':
            continue
        if cond and (o.get('cond') or 'sealed') != cond:
            continue
        by[o['storeId']] = max(by.get(o['storeId'], 0), o['price'])
    if len(by) < 2:
        return None
    vals = sorted(by.values())
    return {'diff': vals[-1] - vals[0], 'stores': len(by), 'hi': vals[-1], 'lo': vals[0]}

def best_buy(item, cond=None):
    ps = [o['price'] for o in item['offers'] if o['type'] == 'buy' and (not cond or (o.get('cond') or 'sealed') == cond)]
    return max(ps) if ps else None

pk_cards = [c for c in data['cards'] if c['game'] == 'pokeca']
pk_boxes = [c for c in data['boxes'] if c['game'] == 'pokeca']

rows = []
for item, is_box in [(c, False) for c in pk_cards] + [(b, True) for b in pk_boxes]:
    sp = buy_spread(item, 'sealed' if is_box else None)
    bp = best_buy(item, 'sealed' if is_box else None)
    if sp and sp['diff'] > 0:
        rows.append((sp['diff'], sp['stores'], item['name'], bp))
rows.sort(reverse=True)
top_diff, top_stores, top_name, top_price = rows[0]
GAP_BADGE = f"差額 ¥{comma(top_diff)} · {top_stores}店"

hadou = next(b for b in data['boxes'] if b['id'] == 'hadou')
hadou_sp = buy_spread(hadou, 'sealed')
kihada = next(c for c in data['cards'] if c['id'] == 'kihada-sar')
kihada_sp = buy_spread(kihada)
osu_ids = {s['id'] for s in data['stores'] if s.get('areaKey') == '大須'}
hadou_osu_best = max(o['price'] for o in hadou['offers']
                     if o['type'] == 'buy' and (o.get('cond') or 'sealed') == 'sealed'
                     and o['storeId'] in osu_ids)
hadou_shinsoku = max(o['price'] for o in hadou['offers']
                     if o['storeId'] == 'shinsoku' and o['type'] == 'buy')
m7_cards = [c for c in pk_cards if c.get('set') == 'M7 ハドウシーカー']
m7_boxes = [b for b in pk_boxes if b['id'] == 'hadou']

# 商品詳細の「最高買取」ラベルは1位店舗のエリアで変わる（同額は offers の並び順で先の店＝JSのreduceと同じ）
_hadou_offers = [o for o in hadou['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == 'sealed']
_hadou_best = max(_hadou_offers, key=lambda o: o['price'])
_hadou_store = next(s for s in data['stores'] if s['id'] == _hadou_best['storeId'])
def best_label(store):
    """app.js の bestStoreLabel() と同じ規則"""
    if store.get('scope') == 'national':
        return '郵送 最高買取' if store.get('areaKey') == '郵送' else '全国 最高買取'
    return '名古屋・大須 最高買取'
HADOU_BEST_LABEL = best_label(_hadou_store)

def matches(c, q):
    return any(q in str(v) for v in [c.get('name'), c.get('code'), c.get('set'), c.get('rarity')] if v)
NANJAMO_COUNT = len([c for c in pk_cards if matches(c, 'ナンジャモ')])
m6_cards = [c for c in pk_cards if c.get('set') == 'M6 ストームエメラルダ']
m5_cards = [c for c in pk_cards if c.get('set') == 'M5 アビスアイ']
girafile_cards = [c for c in pk_cards if any(o['storeId'] == 'girafull' and o['type'] == 'buy' for o in c['offers'])]
rayquaza = next(c for c in data['cards'] if c['id'] == 'm6-rayquaza-mur')
rayquaza_sp = buy_spread(rayquaza)
lugia = next(c for c in data['cards'] if c['id'] == 'm6a-lugia')
lugia_sp = buy_spread(lugia)
cards_all = len(pk_cards)
over5 = [c for c in pk_cards if (best_buy(c) or 0) > 50000]
over5_name = [c['name'] for c in over5]
homura_boxes = [b for b in pk_boxes if any(o['storeId'] == 'homura' and o['type'] == 'buy' and (o.get('cond') or 'sealed') == 'sealed' for o in b['offers'])]
homura_cards = [c for c in pk_cards if any(o['storeId'] == 'homura' and o['type'] == 'buy' for o in c['offers'])]
lucario = next(c for c in data['cards'] if c['id'] == 'mega-lucario-mur')
koduckya_price = max([o['price'] for o in lucario['offers'] if o['storeId'] == 'koduckya' and o['type'] == 'buy']) 
def offer_price(box_id, store_id, cond='sealed'):
    b = next(x for x in data['boxes'] if x['id'] == box_id)
    return max(o['price'] for o in b['offers']
               if o['storeId'] == store_id and (o.get('cond') or 'sealed') == cond)
BR_30TH = offer_price('30th', 'bluerocket')
BR_STORM = offer_price('stormemerald', 'bluerocket')
BR_EB04 = offer_price('eb04', 'bluerocket')
BR_EB01 = offer_price('eb01', 'bluerocket')
SK_MUNIKIS = offer_price('munikis', 'shinsoku')

op18 = next(b for b in data['boxes'] if b['id'] == 'op18')
op18_sp = buy_spread(op18, 'sealed')
bancho_op18 = max(o['price'] for o in op18['offers'] if o['storeId'] == 'bancho' and o['type'] == 'buy')
f151 = next(b for b in data['boxes'] if b['id'] == 'f151')
f151_best = best_buy(f151, 'sealed')
op05 = next(b for b in data['boxes'] if b['id'] == 'op05')
op05_shinsoku = max(o['price'] for o in op05['offers'] if o['storeId'] == 'shinsoku' and o['type'] == 'buy')

scenarios = [
    ("home/pokeca", "state.detail=null; state.tab='home'; state.game='pokeca'; state.query=''; render();", ['今日のBOX買取（発売順）','サヤ取り候補','お得な販売価格','店舗からのお知らせ',f'¥{comma(f151_best)}']),
    ("search/card", "state.tab='search'; state.mode='card'; state.query=''; render();", ['キハダ','メルカリ','最高買取']),
    ("search/box", "state.mode='box'; render();", ['ハドウシーカー','30th CELEBRATION','BOXの発売新しい順']),
    ("search/arb", "state.mode='arb'; render();", ['+¥1,020','仕入れ→買取']),
    ("search/query", "state.mode='card'; state.query='ナンジャモ'; render();", ['ナンジャモ', f'{NANJAMO_COUNT}件']),
    ("search/empty", "state.query='zzz'; render();", ['あれっ、見つかりませんでした']),
    ("favs", "state.tab='favs'; render();", ['お気に入り']),
    ("quote", "state.tab='quote'; render();", ['ハドウシーカー','いま売るなら','店ごとの査定合計']),
    ("stores", "state.tab='stores'; render();", ['トレカマスター','買取ホムラ','宝島 師勝店','プレイズ 大須店','プレイズ 堀田店','プレイズ 名駅店','買取番長','カードショップらいおん','海峡通信','ラントゥ（Runto）買取','KoDuckYa 大須店','シンソク','GIRAFULL','竜星の嵐 名古屋店','トレカプラザ55 大須アメ横店','店舗からのお知らせ']),
    ("detail box", "state.detail={kind:'box',id:'hadou'}; state.tab='home'; render();", ['商品詳細','メルカリ相場','スニダン','売るナビ','シュリンク無し','フリマ相場',HADOU_BEST_LABEL,'🏆 1位','has-ribbon','ネクストジェン']),
    ("detail box mail best", "state.detail={kind:'box',id:'prb02'}; state.tab='home'; render();", ['商品詳細','郵送 最高買取','🏆 1位','ネクストジェン']),
    ("detail card", "state.detail={kind:'card',id:'kihada-sar'}; state.tab='search'; render();", ['キハダ','メルカリ相場','¥7,000','🏆 1位','名古屋・大須 最高買取']),
    ("detail card playze", "state.detail={kind:'card',id:'kihada-sar'}; state.tab='search'; state.detailArea='all'; render();", ['プレイズ 大須店','プレイズ 堀田店','プレイズ 名駅店']),
    ("detail box area osu", "state.detail={kind:'box',id:'hadou'}; state.tab='search'; state.detailCond='sealed'; state.detailArea='大須'; render();", ['海峡通信','AMTAF（アムタフ）名古屋大須店',f'¥{comma(hadou_osu_best)}']),
    ("detail sell tab", "state.detail={kind:'card',id:'kihada-sar'}; state.detailTab='sell'; render();", ['サヤ取り','トレキャン']),
    ("onepiece home", "state.detail=null; state.detailTab='buy'; state.game='onepiece'; state.tab='home'; render();", ['ワンピース','ロマンスドーン','買取最高・']),
    ("onepiece box search", "state.tab='search'; state.mode='box'; state.query=''; render();", ['神の支配','Heroines Edition','新時代の主役']),
    ("onepiece detail", "state.detail={kind:'box',id:'op18'}; state.detailCond='sealed'; state.detailArea='all'; render();", ['神の支配','買取ホムラ',f'¥{comma(bancho_op18)}']),
    ("detail box megadream", "state.detail={kind:'box',id:'megadream'}; state.detailCond='sealed'; state.detailArea='all'; render();", ['メガドリームex','コダック屋','¥10,000']),
    ("detail box hadou mail", "state.detail={kind:'box',id:'hadou'}; state.detailCond='sealed'; state.detailArea='郵送'; render();", ['シンソク','ラントゥ',f'¥{comma(hadou_shinsoku)}']),
    ("onepiece box op05 mail", "state.detail={kind:'box',id:'op05'}; state.detailCond='sealed'; state.detailArea='郵送'; render();", ['新時代の主役','シンソク',f'¥{comma(op05_shinsoku)}']),
    ("detail card koduckya", "state.detail={kind:'card',id:'mega-lucario-mur'}; state.detailArea='大須'; render();", ['メガルカリオZ ex','コダック屋','¥35,000']),
    # ---- v2 features ----
    # 1. 価格差ランキング（ホーム）
    ("v2 home gap", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.band='all'; render();", ['価格差ランキング', GAP_BADGE, top_name]),
    # 2. 最新弾ショートカット（ホーム）
    ("v2 home latest", "state.page=null; state.tab='home'; render();", ['最新弾','ハドウシーカー【M7】', f"{len(m7_cards) + len(m7_boxes)}件"]),
    # 3. 価格帯フィルタ（検索）
    ("v2 search band", "state.page=null; state.detail=null; state.tab='search'; state.mode='card'; state.band='o5'; render();", ['5万円〜', f'{len(over5)}件・最高買取の高い順'] + over5_name[:1]),
    ("v2 search band reset", "state.band='all'; render();", ['すべての価格', f'{cards_all}件・最高買取の高い順']),
    # 4. 最低保証まとめ
    ("v2 home guarantee", "state.page=null; state.tab='home'; state.band='all'; render();", ['最低保証まとめ','三洋堂大須','SAR・SR・UR・HR・CSR','¥250','宝島師勝','¥200']),
    ("v2 guarantee page", "state.page={type:'guarantee'}; state.detail=null; render();", ['最低保証','三洋堂トレカ館 大須店','宝島 師勝店','AMTAF','¥300','30th CELEBRATION（M6a）のARは70円保証','大須店限定キャンペーン']),
    # 5. お店別の買取一覧
    ("v2 store page box", "state.page={type:'store',id:'homura'}; state.storeKind='box'; state.band='all'; render();", ['買取ホムラ 名古屋店','この店の買取アイテム', f'BOX {len(homura_boxes)}件', f'シングル {len(homura_cards)}件','この店の買取']),
    ("v2 store page card", "state.page={type:'store',id:'koduckya'}; state.storeKind='card'; render();", ['KoDuckYa','メガルカリオZ ex', f'¥{comma(koduckya_price)}','他店最高']),
    # 価格差の専用ビュー（検索）
    ("v2 search gap", "state.page=null; state.detail=null; state.tab='search'; state.mode='gap'; state.band='all'; render();", ['価格差の大きい順', GAP_BADGE, '↔']),
    # 最新弾ページ（M7シングル＋BOX）
    ("v2 set page", "state.page={type:'set',label:'ハドウシーカー',code:'M7',set:'M7 ハドウシーカー',boxId:'hadou',release:'2026-11-27'}; state.detail=null; render();", ['ハドウシーカー【M7】', f"シングル {len(m7_cards)}件・BOX {len(m7_boxes)}件", f"{len(m7_cards) + len(m7_boxes)}件・BOX→買取の高い順",'カメックス']),
    # 商品詳細の最大差額表示
    ("v2 detail spread box", "state.page=null; state.detail={kind:'box',id:'hadou'}; state.detailCond='sealed'; state.detailArea='all'; render();", [f"店舗差 最大¥{comma(hadou_sp['diff'])}", f"{hadou_sp['stores']}店で比較"]),
    ("v2 detail spread card", "state.detail={kind:'card',id:'kihada-sar'}; render();", [f"店舗差 最大¥{comma(kihada_sp['diff'])}", f"{kihada_sp['stores']}店で比較"]),
    # ---- 愛知シングル拡充（11/30）----
    ("aichi search m6", "state.detail=null; state.page=null; state.tab='search'; state.mode='card'; state.setFilter='M6 ストームエメラルダ'; state.band='all'; state.query=''; render();", ['メガレックウザex', f'{len(m6_cards)}件']),
    ("aichi search m5", "state.setFilter='M5 アビスアイ'; render();", ['メガダークライex', f'{len(m5_cards)}件']),
    ("aichi rayquaza detail", "state.setFilter='all'; state.detail={kind:'card',id:'m6-rayquaza-mur'}; state.detailCond='sealed'; state.detailArea='all'; render();", ['メガレックウザex', '竜星名古屋', '¥60,000', f"店舗差 最大¥{comma(rayquaza_sp['diff'])}"]),
    ("aichi lugia detail", "state.detail={kind:'card',id:'m6a-lugia'}; render();", ['ルギア', '晴れる屋2', f"¥{comma(best_buy(lugia))}", f"店舗差 最大¥{comma(lugia_sp['diff'])}"]),
    ("aichi girafull store", "state.detail=null; state.page={type:'store',id:'girafull'}; state.storeKind='card'; state.band='all'; state.query=''; render();", ['GIRAFULL', f'シングル {len(girafile_cards)}件', 'メガルカリオZex']),
    ("aichi arashi store", "state.page={type:'store',id:'arashi'}; state.storeKind='card'; render();", ['竜星の嵐 名古屋店', 'シングル', '¥40,000']),
    # ---- v2 onepiece gap ----
    ("v2 onepiece gap", "state.detail=null; state.page=null; state.game='onepiece'; state.mode='gap'; state.band='all'; state.tab='search'; render();", ['価格差の大きい順','神の支配', f"差額 ¥{comma(op18_sp['diff'])} · {op18_sp['stores']}店"]),
]

# ---- はなちゃんの今日の一言（実データから組み立てる） ----
def best_offer(item, cond='sealed'):
    ls = [o for o in item['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond]
    return max(ls, key=lambda o: o['price']) if ls else None

def today_expect(game):
    latest = data['latestSets'][game][0]
    lb = next(b for b in data['boxes'] if b['id'] == latest['boxId'])
    lbo = best_offer(lb)
    lstore = next(s for s in data['stores'] if s['id'] == lbo['storeId'])
    boxes = [b for b in data['boxes'] if b['game'] == game and best_offer(b)]
    top = max(boxes, key=lambda b: best_offer(b)['price'])
    if top['id'] == lb['id']:
        boxes = [b for b in boxes if b['id'] != lb['id']]
        top = max(boxes, key=lambda b: best_offer(b)['price'])
    tbo = best_offer(top)
    tstore = next(s for s in data['stores'] if s['id'] == tbo['storeId'])
    n_stores = len([s for s in data['stores'] if game in s['games']])
    lead, second = lb, top
    lead_o, second_o = lbo, tbo
    if game == 'onepiece' and tbo['price'] > lbo['price']:
        lead, lead_o, second, second_o = top, tbo, lb, lbo
    return [
        'はなちゃんの今日の一言',
        f"『{lead['name']}（{next(s for s in data['stores'] if s['id'] == lead_o['storeId'])['short']} ¥{comma(lead_o['price'])}）』",
        f"『{second['name']}（{next(s for s in data['stores'] if s['id'] == second_o['storeId'])['short']} ¥{comma(second_o['price'])}）』",
        f"全{n_stores}店舗・{len([b for b in data['boxes'] if b['game'] == game])}BOXを比較中",
        f"最新弾「{latest['label']}」をのぞく",
    ]

scenarios += [
    ("hana today pokeca", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.query=''; state.band='all'; render();", today_expect('pokeca')),
    ("hana today onepiece", "state.tab='home'; state.game='onepiece'; render();", ['ワンピは'] + today_expect('onepiece')),
    # ヘッダーの小さなはなちゃん
    ("header mascot", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; render();", ['assets/mascot-96.png', 'hd-mascot']),
]

# ---- PSA10 ----
psa_pk = [c for c in data['psaCards'] if c['game'] == 'pokeca']
psa_op = [c for c in data['psaCards'] if c['game'] == 'onepiece']

def best_psa(item):
    ps = [o['price'] for o in item['offers'] if o['type'] == 'buy']
    return max(ps) if ps else None

psa_top = max(psa_pk, key=best_psa)
psa_mario = next(c for c in psa_pk if c['id'] == 'psa-mario-pikachu-294')
mario_offers = sorted([o['price'] for o in psa_mario['offers'] if o['type'] == 'buy'])
MARIO_HI = mario_offers[-1]
MARIO_LO = mario_offers[0]
MARIO_DIFF = MARIO_HI - MARIO_LO
psa_replay = [c for c in psa_pk if any(o['storeId'] == 'replay' for o in c['offers'])]
psa_shinsoku = [c for c in psa_pk if any(o['storeId'] == 'shinsoku' for o in c['offers'])]
psa_pdg = [c for c in psa_op if any(o['storeId'] == 'pdg' for o in c['offers'])]
psa_op_top = max(psa_op, key=best_psa)

# ---- 郵送買取6店舗 ----
MAIL6 = ['torecabank', 'otachu', 'nextgen', 'morimori', 'rudeya', 'torecaclub']
def store_boxes(sid):
    return [b for b in data['boxes'] if any(o['storeId'] == sid and o['type'] == 'buy' for o in b['offers'])]
def store_psa(sid):
    return [c for c in data['psaCards'] if any(o['storeId'] == sid and o['type'] == 'buy' for o in c['offers'])]
mail6_names = {s['id']: s['name'] for s in data['stores'] if s['id'] in MAIL6}

scenarios += [
    # ホームのPSA10ランキング
    ("psa home pokeca", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.query=''; state.band='all'; state.psaBand='all'; render();",
     ['PSA10 買取ランキング', psa_top['name'], f'¥{comma(best_psa(psa_top))}', 'psa-card']),
    # 検索PSA10タブ
    ("psa search tab", "state.tab='search'; state.mode='psa'; state.query=''; state.psaBand='all'; render();",
     ['PSA10', f'{len(psa_pk)}件・PSA10の最高買取順', 'PSA10', psa_top['name']]),
    ("psa search query", "state.mode='psa'; state.query='リザードン'; state.psaBand='all'; render();",
     ['リザードンVMAX', f'¥{comma(1700000)}']),
    ("psa search band", "state.mode='psa'; state.query=''; state.band='o5'; render();",
     ['すべての価格', '5万円〜']),
    # 店舗ページのPSA10切替
    ("psa store page replay", "state.page={type:'store',id:'replay'}; state.storeKind='psa'; state.band='all'; state.psaBand='all'; state.query=''; render();",
     ['リプレイ名古屋大須店', f'PSA10 {len(psa_replay)}件', 'この店の買取', max(psa_replay, key=lambda c: max(o['price'] for o in c['offers'] if o['storeId'] == 'replay'))['name']]),
    ("psa store page shinsoku", "state.page={type:'store',id:'shinsoku'}; state.storeKind='psa'; render();",
     ['シンソク', f'PSA10 {len(psa_shinsoku)}件', '減額なし']),
    ("psa store page pdg", "state.page={type:'store',id:'pdg'}; state.storeKind='psa'; state.game='onepiece'; state.psaBand='all'; render();",
     ['PDG', f'PSA10 {len(psa_pdg)}件', 'モンキー・D・ルフィ']),
    # 商品詳細（PSA10バッジ・店舗差）
    ("psa detail badge", "state.game='pokeca'; state.page=null; state.detail={kind:'psa',id:'psa-rp-charizard-vmax'}; state.detailTab='buy'; render();",
     ['PSA10', 'リザードンVMAX', 'PSA10の買取価格です', 'グレード', '名古屋・大須 最高買取']),
    ("psa detail spread", "state.detail={kind:'psa',id:'psa-mario-pikachu-294'}; render();",
     ['マリオピカチュウ', 'シンソク', 'トレカバンク', f'店舗差 最大¥{comma(MARIO_DIFF)}', f'¥{comma(MARIO_HI)}']),
    ("psa detail onepiece", "state.game='onepiece'; state.detail={kind:'psa',id:'psa-pdg-00'}; render();",
     ['モンキー・D・ルフィ', 'PDG名駅', f'¥{comma(best_psa(psa_op_top))}', 'PSA10']),
    # ワンピのホームPSA10
    ("psa home onepiece", "state.detail=null; state.page=null; state.tab='home'; state.game='onepiece'; state.psaBand='all'; render();",
     ['PSA10 買取ランキング', psa_op_top['name'], f'¥{comma(best_psa(psa_op_top))}']),
    # 買取番長のPSA保証
    ("psa default store kind", "state.game='pokeca'; state.page={type:'store',id:'replay'}; state.storeKind=defaultStoreKind('replay'); state.band='all'; state.psaBand='all'; state.query=''; render();",
     [f'PSA10 {len(psa_replay)}件', 'この店の買取', 'マリオピカチュウ']),
    ("psa default store koduckya", "state.page={type:'store',id:'homura'}; state.storeKind=defaultStoreKind('homura'); render();",
     ['シングル']),
    ("psa guarantee home", "state.game='pokeca'; state.page=null; state.detail=null; state.tab='home'; render();",
     ['最低保証まとめ', '買取番長', '¥4,000']),
    ("psa guarantee page", "state.game='pokeca'; state.page={type:'guarantee'}; state.detail=null; state.tab='home'; render();",
     ['PSA10 鑑定品（AR・CHRのみ）', 'PSA9 鑑定品（AR・CHRのみ）', '¥2,000', 'トレカクラブ', '¥4,200', '¥6,000']),
    # ---- 郵送買取6店舗 ----
    ("mail6 stores list", "state.game='pokeca'; state.page=null; state.detail=null; state.tab='stores'; render();",
     ['トレカバンク', 'おたちゅう。秋葉原5号店', 'ネクストジェン', '森森買取', '買取ルデヤ', 'トレカクラブ', '郵送買取']),
    ("mail6 store torecabank psa", "state.game='pokeca'; state.page={type:'store',id:'torecabank'}; state.storeKind='psa'; state.band='all'; state.psaBand='all'; state.query=''; render();",
     ['トレカバンク', f'PSA10 {len(store_psa("torecabank"))}件', 'リーリエ', 'マリオピカチュウ', '5万円以上で全国送料無料']),
    ("mail6 store torecaclub psa", "state.page={type:'store',id:'torecaclub'}; state.storeKind='psa'; state.psaBand='all'; render();",
     ['トレカクラブ', f'PSA10 {len(store_psa("torecaclub"))}件', 'ロイヤルマスク', '12:30']),
    ("mail6 store nextgen box", "state.page={type:'store',id:'nextgen'}; state.storeKind='box'; render();",
     ['ネクストジェン', f'BOX {len([b for b in store_boxes("nextgen") if b["game"] == "pokeca"])}件', 'ハドウシーカー', '12BOX']),
    ("mail6 store morimori box", "state.page={type:'store',id:'morimori'}; state.storeKind='box'; render();",
     ['森森買取', f'BOX {len([b for b in store_boxes("morimori") if b["game"] == "pokeca"])}件', '九段北']),
    ("mail6 hadou mail detail", "state.game='pokeca'; state.page=null; state.detail={kind:'box',id:'hadou'}; state.detailCond='sealed'; state.detailArea='郵送'; render();",
     [mail6_names[s] for s in MAIL6 if s != 'torecaclub']),
]

# ---- PSA10 低額帯フィルター（2026-12-06追加） ----
psa_p1 = [c for c in psa_pk if best_psa(c) <= 10000]
psa_p3 = [c for c in psa_pk if 10000 < best_psa(c) <= 30000]
psa_p5 = [c for c in psa_pk if 30000 < best_psa(c) <= 50000]
psa_p1_gap = [c for c in psa_p1 if buy_spread(c) and buy_spread(c)['diff'] > 0]
psa_p1_top = max(psa_p1_gap, key=lambda c: buy_spread(c)['diff'])
psa_p1_top_sp = buy_spread(psa_p1_top)
psa_p1_best = max(psa_p1, key=best_psa)
otachu_psa = [c for c in psa_pk if any(o['storeId'] == 'otachu' for o in c['offers'])]
otachu_p1 = [c for c in otachu_psa if best_psa(c) <= 10000]

scenarios += [
    # ホームの価格帯チップが買取ランキングと価格差ランキングの両方に効く
    ("psa home band p1", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.query=''; state.psaBand='p1'; state.psaSort='price'; render();",
     ['PSA10 買取ランキング', 'PSA10 価格差ランキング', '〜1万円', psa_p1_best['name'], f'¥{comma(best_psa(psa_p1_best))}',
      psa_p1_top['name'], f"差額 ¥{comma(psa_p1_top_sp['diff'])} · {psa_p1_top_sp['stores']}店"]),
    ("psa home band p5", "state.psaBand='p5'; render();",
     ['3〜5万円', 'PSA10 価格差ランキング', max(psa_p5, key=best_psa)['name']]),
    # PSA10タブ：低額帯の件数と「価格差順」
    ("psa search low band", "state.tab='search'; state.mode='psa'; state.query=''; state.psaBand='p1'; state.psaSort='price'; render();",
     [f'{len(psa_p1)}件・PSA10の最高買取順', '〜1万円', psa_p1_best['name']]),
    ("psa search gap sort p1", "state.psaSort='gap'; render();",
     [f'{len(psa_p1_gap)}件・PSA10の価格差順', '価格差順', psa_p1_top['name'], f"差額 ¥{comma(psa_p1_top_sp['diff'])} · {psa_p1_top_sp['stores']}店"]),
    ("psa search p3 band", "state.psaBand='p3'; state.psaSort='price'; render();",
     [f'{len(psa_p3)}件・PSA10の最高買取順', '1〜3万円']),
    # 店舗ページのPSA10も価格帯で絞れる（タブの件数は全体のまま）
    ("psa store otachu p1", "state.tab='stores'; state.page={type:'store',id:'otachu'}; state.storeKind='psa'; state.psaBand='p1'; state.query=''; render();",
     ['おたちゅう', f'PSA10 {len(otachu_psa)}件', f'{len(otachu_p1)}件・この店の買取が高い順', otachu_p1[0]['name']]),
    ("psa filters reset", "state.page=null; state.tab='home'; state.psaBand='all'; state.psaSort='price'; render();",
     ['すべての価格', 'PSA10 買取ランキング']),
]

# ---- 📍 愛知 ↔ 🗾 全国 ワンタップ切替（2026-12-06 大改修） ----
aichi_ids = {s['id'] for s in data['stores'] if s.get('scope') == 'aichi'}
all_ids = {s['id'] for s in data['stores']}
aichi_pk = [s for s in data['stores'] if s.get('scope') == 'aichi' and 'pokeca' in s['games']]
all_pk = [s for s in data['stores'] if 'pokeca' in s['games']]

def top_box_in(ids, cond='sealed'):
    best = None
    for b in pk_boxes:
        for o in b['offers']:
            if o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond and o['storeId'] in ids:
                if best is None or o['price'] > best[1]['price']:
                    best = (b, o)
    return best

aichi_top_b, aichi_top_o = top_box_in(aichi_ids)
trend = data['checkerTrends']
tpk = trend['pokeca'][0]
top = trend['onepiece'][0]
aichi_box_n = len([b for b in pk_boxes if any(o['type'] == 'buy' and o['storeId'] in aichi_ids for o in b['offers'])])

scenarios += [
    ("scope aichi home", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.scope='aichi'; state.query=''; render();",
     ['📍 愛知', '🗾 全国', f'{len(aichi_pk)}店', f'{len(all_pk)}店', aichi_top_b['name'], f'¥{comma(aichi_top_o["price"])}']),
    ("scope all home", "state.scope='all'; render();",
     ['📍 愛知', '🗾 全国', '買取チェッカー 急上昇TOP10（ポケカ）', tpk['name'], f"{tpk['storesUp']}店が値上げ", f'¥{comma(tpk["price"])}', 'kaitori-checker.com']),
    ("scope all trends onepiece", "state.game='onepiece'; state.scope='all'; render();",
     ['急上昇TOP10（ワンピ）', top['name'], f"{top['storesUp']}店が値上げ", f'¥{comma(top["price"])}']),
    ("scope aichi stores", "state.game='pokeca'; state.tab='stores'; state.scope='aichi'; render();",
     [f'店舗一覧（愛知 {len(aichi_pk)}店）', 'トレカマスター', '愛知の店頭買取だけを表示']),
    ("scope all stores", "state.scope='all'; render();",
     [f'店舗一覧（全国 {len(all_pk)}店）', '買取ひよこ🐣', 'Blue Rocket（ブルロケ）秋葉原昭和通り店', 'TCG DELTA 秋葉原店', '全国（郵送買取・秋葉原を含む）の店を表示中']),
    ("scope aichi box count", "state.tab='search'; state.mode='box'; state.band='all'; state.scope='aichi'; state.query=''; render();",
     [f'{aichi_box_n}件・BOXの発売新しい順']),
    ("new store bluerocket", "state.tab='home'; state.scope='all'; state.page={type:'store',id:'bluerocket'}; state.storeKind='box'; state.band='all'; state.query=''; render();",
     ['Blue Rocket（ブルロケ）秋葉原昭和通り店', '30th CELEBRATION', f'¥{comma(BR_30TH)}', 'ストームエメラルダ', f'¥{comma(BR_STORM)}']),
    ("new store bluerocket open", "state.game='onepiece'; state.page={type:'store',id:'bluerocket'}; state.storeKind='box'; state.band='all'; state.query=''; render();",
     ['EGGHEAD CRISIS', f'¥{comma(BR_EB04)}', 'メモリアルコレクション', f'¥{comma(BR_EB01)}']),
    ("new store homura akiba psa", "state.game='pokeca'; state.scope='all'; state.page={type:'store',id:'homura_akiba'}; state.storeKind='psa'; state.psaBand='all'; state.query=''; render();",
     ['買取ホムラ 秋葉原店', 'PSA10 6件', 'ブラッキーVMAX', '¥29,000']),
    ("new store torecalounge box", "state.game='pokeca'; state.scope='all'; state.page={type:'store',id:'torecalounge'}; state.storeKind='box'; state.band='all'; render();",
     ['トレカラウンジ別館 買取センター（秋葉原）', '¥40,000', '¥15,500']),
    ("scope national best label", "state.scope='all'; state.page=null; state.detail={kind:'box',id:'terastal'}; state.detailCond='sealed'; state.detailArea='all'; render();",
     ['テラスタルフェスex', '全国 最高買取']),
    ("shinsoku 16:20 update", "state.scope='all'; state.detail={kind:'box',id:'munikis'}; state.detailArea='郵送'; state.detailCond='sealed'; render();",
     ['シンソク', f'¥{comma(SK_MUNIKIS)}']),
]

# 「📍 愛知」では全国の店・急上昇TOP10を出さない（ネガティブ確認）
negative_scenarios = [
    ("aichi hides national", "state.detail=null; state.page=null; state.tab='home'; state.game='pokeca'; state.scope='aichi'; state.query=''; render();",
     ['買取チェッカー 急上昇TOP10（ポケカ）', '買取ひよこ🐣', 'Blue Rocket']),
    ("aichi stores hide mail", "state.tab='stores'; state.game='pokeca'; state.scope='aichi'; render();",
     ['シンソク（トレカ買取・販売）', 'ラントゥ（Runto）買取', '買取ひよこ🐣（郵送買取専門店）']),
    ("all shows national", "state.scope='all'; state.tab='stores'; render();",
     []),
]

# ---- static: アイコン・テーマ色・はなちゃんピンク ----
html_src = open(f'{BASE}/index.html', encoding='utf-8').read()
css_src = open(f'{BASE}/styles.css', encoding='utf-8').read()
static_checks = [
    ('<link rel="icon" href="favicon.ico"', html_src),
    ('<link rel="icon" type="image/png" href="favicon.png"', html_src),
    ('<link rel="apple-touch-icon" href="assets/apple-touch-icon.png"', html_src),
    ('<meta name="apple-mobile-web-app-title" content="ハナトレ！名古屋">', html_src),
    ('<meta name="theme-color" content="#fff0f5">', html_src),
    ('--pink: #ff5c8d', css_src),
    ('.hana-card', css_src),
]
static_fails = 0
for need, src in static_checks:
    ok = need in src
    if not ok:
        static_fails += 1
    print(('OK ' if ok else 'NG ') + 'static ' + need[:52])
for bad in ['#1f6bff', 'var(--blue)']:
    ok = bad not in css_src
    if not ok:
        static_fails += 1
    print(('OK ' if ok else 'NG ') + f'static no {bad}')

import struct, os
for path, want in [('assets/icon-512.png', (512, 512)), ('assets/apple-touch-icon.png', (180, 180)), ('assets/mascot-96.png', (96, 96))]:
    full = f'{BASE}/{path}'
    with open(full, 'rb') as fh:
        head = fh.read(24)
    w, h = struct.unpack('>II', head[16:24])
    ok = (w, h) == want
    if not ok:
        static_fails += 1
    print(('OK ' if ok else 'NG ') + f'static {path} {w}x{h}')
with open(f'{BASE}/favicon.ico', 'rb') as fh:
    ico = fh.read(6)
ok = ico[:4] == b'\x00\x00\x01\x00' and ico[4] > 0
if not ok:
    static_fails += 1
print(('OK ' if ok else 'NG ') + f'static favicon.ico ({ico[4]} images)')

fails = static_fails

# ---- PSA10 データの整合性（出典・日付・画像）----
bad_offers = [c['id'] for c in data['psaCards']
              if not c.get('offers') or any((not o.get('sourceUrl')) or (not o.get('asOf')) or (not o.get('price')) for o in c['offers'])]
missing_img = []
for c in data['psaCards']:
    img = c.get('image') or ''
    if img.startswith('./'):
        img = img[2:]
    if img and not os.path.exists(f'{BASE}/{img}'):
        missing_img.append(c['id'])
for label, bad in [('psa offers sourceUrl/asOf/price', bad_offers), ('psa image files', missing_img)]:
    ok = not bad
    if not ok:
        fails += 1
    print(('OK ' if ok else 'NG ') + f'data {label}' + ('' if ok else f' {bad[:5]}'))

for name, js, expects in scenarios:
    # 既存シナリオは「🗾 全国」（全店）表示を前提に検証する。
    # 「📍 愛知」表示は state.scope='aichi' を明示する scope シナリオで検証。
    if 'state.scope' not in js:
        ctx.eval("state.scope='all';")
    ctx.eval(js)
    html = ctx.eval("document.getElementById('view').innerHTML + document.getElementById('appHeader').innerHTML + document.getElementById('tabbar').innerHTML + document.getElementById('ctaSlot').innerHTML")
    problems = []
    for e in expects:
        if e not in html:
            problems.append(f'missing: {e}')
    for bad in ['undefined', 'NaN', 'null円', '[object Object]', '比べると得', '調べると得']:
        if bad in html:
            problems.append(f'contains: {bad}')
    status = 'OK ' if not problems else 'NG '
    if problems: fails += 1
    print(f'{status}{name:22s} len={len(html):6d} {" / ".join(problems)}')

for name, js, forbid in negative_scenarios:
    if 'state.scope' not in js:
        ctx.eval("state.scope='all';")
    ctx.eval(js)
    html = ctx.eval("document.getElementById('view').innerHTML + document.getElementById('appHeader').innerHTML")
    problems = [f'contains: {b}' for b in forbid if b in html]
    status = 'OK ' if not problems else 'NG '
    if problems: fails += 1
    print(f'{status}{name:22s} len={len(html):6d} {" / ".join(problems)}')

print()
# BOX一覧が発売日の新しい順（data.json の boxes 順）で出ているか
for game in ('pokeca', 'onepiece'):
    ctx.eval(f"state.scope='all'; state.detail=null; state.page=null; state.tab='search'; state.mode='box'; state.game='{game}'; state.query=''; state.band='all'; render();")
    h = ctx.eval("document.getElementById('view').innerHTML")
    names = [b['name'] for b in data['boxes'] if b['game'] == game]
    pos = [h.find(n) for n in names]
    ok = all(p >= 0 for p in pos) and pos == sorted(pos)
    if not ok:
        fails += 1
    print(('OK ' if ok else 'NG ') + f'box release order {game} ' + ' -> '.join(names[:3]))

print('RESULT:', 'ALL PASS' if fails == 0 else f'{fails} scenario(s) failed')

# summary of counts for sanity
print('cards pokeca/onepiece:', ctx.eval("cardsFor('pokeca').length"), '/', ctx.eval("cardsFor('onepiece').length"))
print('boxes pokeca/onepiece:', ctx.eval("boxesFor('pokeca').length"), '/', ctx.eval("boxesFor('onepiece').length"))
print('stores:', ctx.eval("state.data.stores.length"))
sys.exit(1 if fails else 0)
