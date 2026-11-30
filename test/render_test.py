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
]

fails = 0
for name, js, expects in scenarios:
    ctx.eval(js)
    html = ctx.eval("document.getElementById('view').innerHTML + document.getElementById('appHeader').innerHTML + document.getElementById('tabbar').innerHTML + document.getElementById('ctaSlot').innerHTML")
    problems = []
    for e in expects:
        if e not in html:
            problems.append(f'missing: {e}')
    for bad in ['undefined', 'NaN', 'null円', '[object Object]']:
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
