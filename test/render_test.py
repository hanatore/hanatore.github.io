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
m7_cards = [c for c in pk_cards if c.get('set') == 'M7 ハドウシーカー']
m7_boxes = [b for b in pk_boxes if b['id'] == 'hadou']

cards_all = len(pk_cards)
over5 = [c for c in pk_cards if (best_buy(c) or 0) > 50000]
over5_name = [c['name'] for c in over5]
homura_boxes = [b for b in pk_boxes if any(o['storeId'] == 'homura' and o['type'] == 'buy' and (o.get('cond') or 'sealed') == 'sealed' for o in b['offers'])]
homura_cards = [c for c in pk_cards if any(o['storeId'] == 'homura' and o['type'] == 'buy' for o in c['offers'])]
lucario = next(c for c in data['cards'] if c['id'] == 'mega-lucario-mur')
koduckya_price = max([o['price'] for o in lucario['offers'] if o['storeId'] == 'koduckya' and o['type'] == 'buy']) 
op18 = next(b for b in data['boxes'] if b['id'] == 'op18')
op18_sp = buy_spread(op18, 'sealed')

scenarios = [
    ("home/pokeca", "state.detail=null; state.tab='home'; state.game='pokeca'; state.query=''; render();", ['買取ランキング','サヤ取り候補','お得な販売価格','店舗からのお知らせ','¥43,300']),
    ("search/card", "state.tab='search'; state.mode='card'; state.query=''; render();", ['キハダ','メルカリ','最高買取']),
    ("search/box", "state.mode='box'; render();", ['ハドウシーカー','30th CELEBRATION','BOXの最高買取順']),
    ("search/arb", "state.mode='arb'; render();", ['+¥1,020','仕入れ→買取']),
    ("search/query", "state.mode='card'; state.query='ナンジャモ'; render();", ['ナンジャモ','1件']),
    ("search/empty", "state.query='zzz'; render();", ['一致するカードがありません']),
    ("favs", "state.tab='favs'; render();", ['お気に入り']),
    ("quote", "state.tab='quote'; render();", ['ハドウシーカー','いま売るなら','店ごとの査定合計']),
    ("stores", "state.tab='stores'; render();", ['トレカマスター','買取ホムラ','宝島 師勝店','プレイズ 大須店','プレイズ 堀田店','プレイズ 名駅店','買取番長','カードショップらいおん','海峡通信','ラントゥ（Runto）買取','KoDuckYa 大須店','シンソク','店舗からのお知らせ']),
    ("detail box", "state.detail={kind:'box',id:'hadou'}; state.tab='home'; render();", ['商品詳細','メルカリ相場','スニダン','売るナビ','シュリンク無し','フリマ相場','名古屋・大須 最高買取','🏆 1位','買取ホムラ']),
    ("detail card", "state.detail={kind:'card',id:'kihada-sar'}; state.tab='search'; render();", ['キハダ','メルカリ相場','¥7,000','🏆 1位','名古屋・大須 最高買取']),
    ("detail card playze", "state.detail={kind:'card',id:'kihada-sar'}; state.tab='search'; state.detailArea='all'; render();", ['プレイズ 大須店','プレイズ 堀田店','プレイズ 名駅店']),
    ("detail box area osu", "state.detail={kind:'box',id:'hadou'}; state.tab='search'; state.detailCond='sealed'; state.detailArea='大須'; render();", ['海峡通信','買取EXPO','¥6,500']),
    ("detail sell tab", "state.detail={kind:'card',id:'kihada-sar'}; state.detailTab='sell'; render();", ['サヤ取り','トレキャン']),
    ("onepiece home", "state.detail=null; state.detailTab='buy'; state.game='onepiece'; state.tab='home'; render();", ['ワンピース','ロマンスドーン','買取最高・']),
    ("onepiece box search", "state.tab='search'; state.mode='box'; state.query=''; render();", ['神の支配','Heroines Edition','新時代の主役']),
    ("onepiece detail", "state.detail={kind:'box',id:'op18'}; state.detailCond='sealed'; state.detailArea='all'; render();", ['神の支配','買取ホムラ','¥6,400']),
    ("detail box megadream", "state.detail={kind:'box',id:'megadream'}; state.detailCond='sealed'; state.detailArea='all'; render();", ['メガドリームex','コダック屋','¥10,000']),
    ("detail box hadou mail", "state.detail={kind:'box',id:'hadou'}; state.detailCond='sealed'; state.detailArea='郵送'; render();", ['シンソク','ラントゥ','¥6,500']),
    ("onepiece box op05 mail", "state.detail={kind:'box',id:'op05'}; state.detailCond='sealed'; state.detailArea='郵送'; render();", ['新時代の主役','シンソク','¥38,100']),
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
    # ワンピースの価格差（BOXのみ）
    ("v2 onepiece gap", "state.detail=null; state.page=null; state.game='onepiece'; state.mode='gap'; state.band='all'; state.tab='search'; render();", ['価格差の大きい順','神の支配', f"差額 ¥{comma(op18_sp['diff'])} · {op18_sp['stores']}店"]),
]

fails = 0
for name, js, expects in scenarios:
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

print()
print('RESULT:', 'ALL PASS' if fails == 0 else f'{fails} scenario(s) failed')

# summary of counts for sanity
print('cards pokeca/onepiece:', ctx.eval("cardsFor('pokeca').length"), '/', ctx.eval("cardsFor('onepiece').length"))
print('boxes pokeca/onepiece:', ctx.eval("boxesFor('pokeca').length"), '/', ctx.eval("boxesFor('onepiece').length"))
print('stores:', ctx.eval("state.data.stores.length"))
sys.exit(1 if fails else 0)
