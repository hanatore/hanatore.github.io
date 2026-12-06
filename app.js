'use strict';

/* =========================================================
   ハナトレ！名古屋 — 個人用プロトタイプ (v0.4)
   ・data.json を差し替えるだけで全画面が更新される
   ・お気に入り／手持ち／履歴は localStorage（端末内のみ）
   ========================================================= */

const LS = {
  game: 'ttn.game',
  scope: 'ttn.scope.v1',
  favs: 'ttn.favs.v1',
  holdings: 'ttn.holdings.v1',
  hist: 'ttn.hist.v1'
};

/* 表示エリア：📍愛知＝愛知の店頭買取 / 🗾全国＝郵送・秋葉原など全国の店も含む比較 */
const SCOPES = [
  { id: 'aichi', label: '📍 愛知', sub: '愛知の店頭買取' },
  { id: 'all', label: '🗾 全国', sub: '郵送・秋葉原も' }
];

const TABS = [
  { id: 'home', label: 'ホーム', icon: 'home' },
  { id: 'search', label: '検索', icon: 'search' },
  { id: 'favs', label: 'お気に入り', icon: 'heart' },
  { id: 'quote', label: '見積もり', icon: 'calc' },
  { id: 'stores', label: '設定', icon: 'gear' }
];

const TAB_TITLE = { home: 'ホーム', search: '検索', favs: 'お気に入り', quote: '見積もり', stores: '店舗・設定' };

const GAME_ICON = { pokeca: '🎴', onepiece: '🏴‍☠️' };

const ICON_PATHS = {
  home: '<path d="M3.5 10.6 12 3.6l8.5 7v9.1a1.3 1.3 0 0 1-1.3 1.3h-4.6v-6.2H9.4V21H4.8a1.3 1.3 0 0 1-1.3-1.3z"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m16.4 16.4 4.1 4.1"/>',
  heart: '<path d="M12 20.4s-7.4-4.6-9.1-9C1.4 7.9 3.3 4.9 6.6 4.9c2 0 3.7 1.1 4.6 2.6l.8 1.2.8-1.2c.9-1.5 2.6-2.6 4.6-2.6 3.3 0 5.2 3 3.7 6.5-1.7 4.4-9.1 9-9.1 9z"/>',
  calc: '<rect x="5" y="3" width="14" height="18" rx="2.2"/><path d="M8.5 7.5h7M8.5 12h.01M12 12h.01M15.5 12h.01M8.5 16h.01M12 16h.01M15.5 16h.01"/>',
  gear: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v2.4M12 18.8v2.4M4.6 7.8l2 1.2M17.4 15l2 1.2M4.6 16.2l2-1.2M17.4 9l2-1.2"/>',
  chevron: '<path d="m9 5 7 7-7 7"/>',
  chevronL: '<path d="m15 5-7 7 7 7"/>',
  star: '<path d="m12 3.6 2.6 5.4 5.9.8-4.3 4.1 1.1 5.9-5.3-2.9-5.3 2.9 1.1-5.9L3.5 9.8l5.9-.8z"/>',
  map: '<path d="M12 21s6.5-6 6.5-11a6.5 6.5 0 1 0-13 0C5.5 15 12 21 12 21z"/><circle cx="12" cy="10" r="2.4"/>',
  clock: '<circle cx="12" cy="12" r="8.4"/><path d="M12 7.6V12l3 1.8"/>',
  verify: '<path d="m5 12.6 4.2 4.2L19 6.8"/>',
  cam: '<path d="M4 8.5h2.2l1.4-2h8.8l1.4 2H20a1.4 1.4 0 0 1 1.4 1.4v8.2A1.4 1.4 0 0 1 20 19.5H4a1.4 1.4 0 0 1-1.4-1.4v-8.2A1.4 1.4 0 0 1 4 8.5z"/><circle cx="12" cy="13.6" r="3.4"/>',
  building: '<path d="M4 20.5V6.4L12 3l8 3.4v14.1"/><path d="M9 20.5v-5h6v5M8 9.5h.01M12 9.5h.01M16 9.5h.01M8 12.5h.01M12 12.5h.01M16 12.5h.01"/>',
  tag: '<path d="M20.2 12.8 12.8 20.2a1.8 1.8 0 0 1-2.5 0L3 12.9V3h9.9l7.3 7.3a1.8 1.8 0 0 1 0 2.5z"/><circle cx="7.6" cy="7.6" r="1.2"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  coin: '<circle cx="12" cy="12" r="8.6"/><path d="M12 7.4v9.2M9.6 9.4h3.6a1.9 1.9 0 0 1 0 3.8H9.6a1.9 1.9 0 0 0 0 3.8h4"/>',
  history: '<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4h4"/><path d="M12 8v4.4l3 1.8"/>',
  x: '<path d="M4 4l16 16M20 4 4 20"/>'
};

function icon(name, cls) {
  return `<svg class="${cls || ''}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON_PATHS[name] || ''}</svg>`;
}

/* ---------------- state ---------------- */

const state = {
  data: null,
  game: 'pokeca',
  scope: 'aichi',
  tab: 'home',
  mode: 'card',
  query: '',
  setFilter: 'all',
  boxCond: 'sealed',
  band: 'all',
  psaBand: 'u3',
  psaSort: 'price',
  minDiff: 0,
  open: new Set(),
  page: null,
  storeKind: 'card',
  detail: null,
  detailTab: 'buy',
  detailMail: false,
  detailArea: 'all',
  detailCond: 'sealed',
  favs: { pokeca: [], onepiece: [] },
  holdings: { pokeca: [], onepiece: [] },
  hist: { pokeca: [], onepiece: [] },
  sheet: null
};

const AREAS = ['すべて', '大須', '上前津', '栄', '名駅', '堀田', '清水', '豊橋', '北名古屋', '秋葉原', '郵送'];

const BANDS = [
  { id: 'all', label: 'すべて' },
  { id: 'u1', label: '〜1万円' },
  { id: 'u5', label: '〜5万円' },
  { id: 'o5', label: '5万円〜' }
];

/* PSA10用の細かい価格帯（低額帯を見つけやすくする） */
const PSA_BANDS = [
  { id: 'u3', label: '〜3万円' },
  { id: 'p1', label: '〜1万円' },
  { id: 'p3', label: '1〜3万円' },
  { id: 'p5', label: '3〜5万円' },
  { id: 'p10', label: '5万円〜10万円' },
  { id: 'po10', label: '10万円〜' },
  { id: 'all', label: 'すべての価格' }
];

/* ---------------- utils ---------------- */

const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const comma = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const yen = (n) => (n == null || n === '' ? '—' : '¥' + comma(Number(n)));
const num = (n) => comma(Number(n));
const clone = (v) => JSON.parse(JSON.stringify(v));

function ago(iso) {
  if (!iso) return '';
  const base = new Date(state.data ? state.data.meta.updatedAt : Date.now());
  const d = new Date(String(iso).length <= 10 ? iso + 'T12:00:00+09:00' : iso);
  if (Number.isNaN(d.getTime())) return '';
  const days = Math.round((new Date(base.getFullYear(), base.getMonth(), base.getDate()) - new Date(d.getFullYear(), d.getMonth(), d.getDate())) / 86400000);
  if (days <= 0) return '今日';
  if (days === 1) return '昨日';
  return `${days}日前`;
}

function md(iso) {
  if (!iso) return '—';
  const p = String(iso).split('-');
  return p.length === 3 ? `${Number(p[1])}/${Number(p[2])}` : iso;
}

const GRADS = [
  'linear-gradient(140deg,#eaf1ff,#cfe0ff)',
  'linear-gradient(140deg,#fff0e6,#ffd9bf)',
  'linear-gradient(140deg,#e9f7ee,#c9ecd9)',
  'linear-gradient(140deg,#fdecf2,#ffd4e3)',
  'linear-gradient(140deg,#f3edff,#ddd0ff)',
  'linear-gradient(140deg,#e8f7f9,#c6e9ef)'
];

function gradOf(seed) {
  let h = 0;
  const s = String(seed);
  for (let i = 0; i < s.length; i += 1) h = (h * 31 + s.charCodeAt(i)) % 997;
  return GRADS[h % GRADS.length];
}

const STORE_COLORS = ['#e13268', '#e0453f', '#0e9f6e', '#8b5cf6', '#f59e0b', '#0ea5e9', '#db2777', '#475569', '#16a34a', '#ea580c', '#4f46e5'];

/* ---------------- data accessors ---------------- */

const gameObj = (id) => state.data.games.find((g) => g.id === id);
const storeById = (id) => state.data.stores.find((s) => s.id === id);
/* 店舗の scope（aichi / national）と、いまの表示エリア判定 */
const scopeOf = (id) => { const s = storeById(id); return s ? (s.scope || 'aichi') : 'national'; };
const inScope = (id) => state.scope === 'all' || scopeOf(id) === 'aichi';
const storesFor = (g) => state.data.stores.filter((s) => s.games.includes(g) && inScope(s.id));
const scopedStoreCount = (g) => storesFor(g).length;
const cardsFor = (g) => state.data.cards.filter((c) => c.game === g);
const boxesFor = (g) => state.data.boxes.filter((b) => b.game === g);
const psaFor = (g) => (state.data.psaCards || []).filter((c) => c.game === g);

function findItem(kind, id) {
  const pool = kind === 'box' ? state.data.boxes
    : kind === 'psa' ? (state.data.psaCards || [])
      : state.data.cards;
  return pool.find((x) => x.id === id) || null;
}
const itemKey = (kind, id) => `${kind}:${id}`;
const parseKey = (k) => { const [kind, ...rest] = String(k).split(':'); return { kind, id: rest.join(':') }; };

const buyOffers = (item) => item.offers.filter((o) => o.type === 'buy' && inScope(o.storeId));
const sellOffers = (item) => item.offers.filter((o) => o.type === 'sell' && inScope(o.storeId));
const hasScopedBuy = (item, cond) => buyOffers(item).some((o) => !cond || (o.cond || 'sealed') === cond);

function bestBuy(item, cond) {
  let list = buyOffers(item);
  if (cond) list = list.filter((o) => (o.cond || 'sealed') === cond);
  return list.slice().sort((a, b) => b.price - a.price)[0] || null;
}
function cheapestSell(item) {
  return sellOffers(item).slice().sort((a, b) => a.price - b.price)[0] || null;
}
function arbOf(card) {
  const sell = cheapestSell(card);
  const buy = bestBuy(card);
  if (!sell || !buy || sell.storeId === buy.storeId) return null;
  return { sell, buy, diff: buy.price - sell.price };
}
const marketOf = (item) => {
  const m = item.mercariPrice;
  return { m, s: item.snkrdunkPrice, mNet: m ? Math.floor(m * 0.9) : null };
};
const storeCount = (item) => new Set(buyOffers(item).map((o) => o.storeId)).size;
const storeCountCond = (item, cond) => new Set(buyOffers(item)
  .filter((o) => !cond || (o.cond || 'sealed') === cond).map((o) => o.storeId)).size;
const boxCond = () => (state.game === 'pokeca' ? state.boxCond : 'sealed');

/* 価格帯フィルタ（最高買取価格で絞り込み） */
function inBand(price, band) {
  const b = band === undefined ? state.band : band;
  if (b === 'all') return true;
  if (price == null) return false;
  if (b === 'u1' || b === 'p1') return price <= 10000;
  if (b === 'u3') return price <= 30000;
  if (b === 'p3') return price > 10000 && price <= 30000;
  if (b === 'p5') return price > 30000 && price <= 50000;
  if (b === 'p10') return price > 50000 && price <= 100000;
  if (b === 'po10') return price > 100000;
  if (b === 'u5') return price > 10000 && price <= 50000;
  return price > 50000;
}

function psaBandChipsHtml() {
  return `<div class="chips">${PSA_BANDS.map((b) => `<button class="chip" type="button" data-act="psa-band" data-band="${b.id}" aria-pressed="${state.psaBand === b.id}">${b.label}</button>`).join('')}</div>`;
}

function psaSortChipsHtml() {
  return `<div class="chips">${[['price', '最高買取順'], ['gap', '価格差順']].map(([id, label]) => `<button class="chip" type="button" data-act="psa-sort" data-sort="${id}" aria-pressed="${state.psaSort === id}">${label}</button>`).join('')}</div>`;
}

/* PSA10の店舗差ランキング（2店以上で価格差があるもの） */
function psaGapRows(list, band) {
  return (list || psaFor(state.game))
    .map((item) => ({ kind: 'psa', item, g: buySpread(item), p: bestBuy(item) }))
    .filter((x) => x.g && x.g.diff > 0)
    .filter((x) => inBand(x.p ? x.p.price : null, band === undefined ? state.psaBand : band))
    .sort((a, b) => b.g.diff - a.g.diff);
}

/* 店舗ごとの最高買取を比べ、最高値と最安値の差を返す（2店舗以上のときだけ） */
function buySpread(item, cond) {
  let list = buyOffers(item);
  if (cond) list = list.filter((o) => (o.cond || 'sealed') === cond);
  const byStore = {};
  list.forEach((o) => {
    const cur = byStore[o.storeId];
    if (!cur || o.price > cur.price) byStore[o.storeId] = o;
  });
  const offers = Object.keys(byStore).map((k) => byStore[k]).sort((a, b) => b.price - a.price);
  if (offers.length < 2) return null;
  const hi = offers[0];
  const lo = offers[offers.length - 1];
  return { hi, lo, diff: hi.price - lo.price, stores: offers.length };
}

const allItems = (g) => cardsFor(g).map((item) => ({ kind: 'card', item }))
  .concat(boxesFor(g).map((item) => ({ kind: 'box', item })));

function gapRows(band) {
  return allItems(state.game)
    .map(({ kind, item }) => ({
      kind,
      item,
      g: buySpread(item, kind === 'box' ? boxCond() : undefined),
      p: bestBuy(item, kind === 'box' ? boxCond() : undefined)
    }))
    .filter((x) => x.g && x.g.diff > 0)
    .filter((x) => inBand(x.p ? x.p.price : null, band))
    .sort((a, b) => b.g.diff - a.g.diff);
}

const guaranteesAll = () => (state.data.guarantees || []).filter((g) => !g.game || g.game === state.game);
const guaranteesFor = (storeId) => guaranteesAll().filter((g) => g.storeId === storeId);
function guaranteeStoreIds() {
  const ids = [];
  guaranteesAll().forEach((g) => { if (!ids.includes(g.storeId) && inScope(g.storeId)) ids.push(g.storeId); });
  return ids;
}
function latestSets() {
  const map = state.data.latestSets || {};
  return map[state.game] || [];
}
function setItems(ls) {
  const cards = cardsFor(state.game).filter((c) => (ls.set ? c.set === ls.set : false));
  const boxes = boxesFor(state.game).filter((b) => b.id === ls.boxId);
  return { cards, boxes };
}

function searchKeyword(item, kind) {
  if (kind === 'box') return item.name;
  if (item.code && item.code !== '—') return `${item.name} ${item.code}`;
  return `${item.name} ${item.rarity || ''}`.trim();
}
const mercariUrl = (kw) => `https://jp.mercari.com/search?keyword=${encodeURIComponent(kw)}`;
const snkrdunkUrl = (kw) => `https://snkrdunk.com/search?keywords=${encodeURIComponent(kw)}`;

function xBuyUrl(storeId) {
  const s = storeById(storeId);
  if (s && s.buybackUrl) return s.buybackUrl;
  const word = (gameObj(state.game) || {}).searchWord || 'トレカ';
  const q = `from:${s ? s.x : ''} 買取 ${word}`;
  return `https://x.com/search?q=${encodeURIComponent(q)}&f=live`;
}
const mapUrl = (s) => `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${s.name} ${s.address || ''}`)}`;

/* ---------------- persistence ---------------- */

function save(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* noop */ }
}
function loadPrefs() {
  try {
    const g = localStorage.getItem(LS.game);
    if (g && gameObj(g)) state.game = g;
    const sc = localStorage.getItem(LS.scope);
    if (sc === 'aichi' || sc === 'all') state.scope = sc;
    const f = JSON.parse(localStorage.getItem(LS.favs) || 'null');
    if (f) { state.favs.pokeca = Array.isArray(f.pokeca) ? f.pokeca : []; state.favs.onepiece = Array.isArray(f.onepiece) ? f.onepiece : []; }
    const h = JSON.parse(localStorage.getItem(LS.holdings) || 'null');
    if (h) {
      state.holdings.pokeca = sanitizeHoldings(h.pokeca);
      state.holdings.onepiece = sanitizeHoldings(h.onepiece);
    } else {
      state.holdings.pokeca = clone((state.data.demoHoldings || {}).pokeca || []);
      state.holdings.onepiece = clone((state.data.demoHoldings || {}).onepiece || []);
      save(LS.holdings, state.holdings);
    }
    const hi = JSON.parse(localStorage.getItem(LS.hist) || 'null');
    if (hi) { state.hist.pokeca = Array.isArray(hi.pokeca) ? hi.pokeca : []; state.hist.onepiece = Array.isArray(hi.onepiece) ? hi.onepiece : []; }
  } catch (e) { /* localStorage 不可でも動く */ }
}
function sanitizeHoldings(list) {
  if (!Array.isArray(list)) return [];
  return list.filter((h) => h && (h.kind === 'box' || h.kind === 'card') && typeof h.id === 'string')
    .map((h) => ({ kind: h.kind, id: h.id, qty: Math.max(1, Math.min(99, Number(h.qty) || 1)), cond: h.kind === 'box' ? (h.cond === 'opened' ? 'opened' : 'sealed') : '' }));
}
const holdingsNow = () => { if (!state.holdings[state.game]) state.holdings[state.game] = []; return state.holdings[state.game]; };
const favsNow = () => { if (!state.favs[state.game]) state.favs[state.game] = []; return state.favs[state.game]; };
const histNow = () => { if (!state.hist[state.game]) state.hist[state.game] = []; return state.hist[state.game]; };
const isFav = (kind, id) => favsNow().includes(itemKey(kind, id));

function pushHist(kind, id) {
  const key = itemKey(kind, id);
  const arr = histNow().filter((k) => k !== key);
  arr.unshift(key);
  state.hist[state.game] = arr.slice(0, 12);
  save(LS.hist, state.hist);
}

/* ---------------- shared parts ---------------- */

function thumb(item, kind, cls) {
  if (item.image) return `<div class="thumb has-photo is-${kind} ${cls || ''}"><img src="${esc(item.image)}" alt="${esc(item.name || '')}" loading="lazy"></div>`;
  return `<div class="thumb ${cls || ''}" style="background:${gradOf(item.id)}">${kind === 'box' ? '📦' : kind === 'psa' ? '💎' : '🎴'}</div>`;
}

function avatar(store, size) {
  const i = state.data.stores.findIndex((s) => s.id === store.id);
  const ch = (store.short || store.name || '?').trim().slice(0, 1);
  return `<div class="avatar" style="background:${STORE_COLORS[i % STORE_COLORS.length]}${size ? `;width:${size}px;height:${size}px` : ''}">${esc(ch)}</div>`;
}

/* 商品詳細の「最高買取」ラベル：全国の店（郵送以外）が1位のときは「全国 最高買取」 */
function bestStoreLabel(s) {
  if (!s) return '名古屋・大須 最高買取';
  if (s.scope === 'national') return s.areaKey === '郵送' ? '郵送 最高買取' : '全国 最高買取';
  return '名古屋・大須 最高買取';
}

function pageTitle() {
  if (!state.page) return '';
  if (state.page.type === 'store') {
    const s = storeById(state.page.id);
    return s ? s.name : '店舗';
  }
  if (state.page.type === 'set') return `${state.page.label}${state.page.code ? '【' + state.page.code + '】' : ''}`;
  if (state.page.type === 'guarantee') return '最低保証まとめ';
  return '';
}

function headerHtml() {
  if (state.page) {
    return `<div class="hd">
      <div class="hd-left"><button class="back-btn" type="button" data-act="back">${icon('chevronL')}戻る</button></div>
      <div class="hd-title">${esc(pageTitle())}</div>
      <div class="hd-right"></div>
    </div>`;
  }
  if (state.detail) {
    const { kind, id } = state.detail;
    const item = findItem(kind, id);
    const fav = item ? isFav(kind, id) : false;
    return `<div class="hd">
      <div class="hd-left"><button class="back-btn" type="button" data-act="back">${icon('chevronL')}戻る</button></div>
      <div class="hd-title">商品詳細</div>
      <div class="hd-right">
        <button class="fav-toggle ${fav ? 'on' : ''}" type="button" data-act="fav" data-kind="${esc(kind)}" data-id="${esc(id)}">${icon('star')}${fav ? '保存済み' : '保存'}</button>
      </div>
    </div>`;
  }
  const g = gameObj(state.game) || { label: 'トレカ' };
  const gameStores = state.data.stores.filter((s) => s.games.includes(state.game));
  const counts = { aichi: gameStores.filter((s) => (s.scope || 'aichi') === 'aichi').length, all: gameStores.length };
  const scopeBar = `<div class="scope-bar" role="group" aria-label="表示するエリア">
      ${SCOPES.map((sc) => `<button class="scope-btn" type="button" data-act="scope" data-scope="${sc.id}" aria-pressed="${state.scope === sc.id}" title="${esc(sc.sub)}">
        <span class="sb-label">${sc.label}</span><b>${counts[sc.id]}店</b>
      </button>`).join('')}
    </div>`;
  return `<div class="hd">
    <div class="hd-left">
      <button class="hd-mascot" type="button" data-act="tab" data-tab="home" aria-label="ホームへ">
        <img src="assets/mascot-96.png" alt="はなちゃん" width="34" height="34">
      </button>
    </div>
    <div class="hd-title">${esc(TAB_TITLE[state.tab] || 'ホーム')}</div>
    <div class="hd-right">
      <button class="game-pill" type="button" data-act="game-sheet">
        <span class="gp-ico">${GAME_ICON[state.game] || '🎴'}</span>
        <span>${esc(g.label === 'ポケカ' ? 'ポケモン' : g.label)}</span>
        ${icon('chevron', 'chev')}
      </button>
    </div>
  </div>${scopeBar}`;
}

function tabbarHtml() {
  return TABS.map((t) => `<button class="tab" type="button" role="tab" data-act="tab" data-tab="${t.id}" aria-selected="${state.tab === t.id && !state.detail && !state.page}">
    ${icon(t.icon)}<span>${t.label}</span></button>`).join('');
}

function ctaHtml() {
  if (state.tab !== 'home' || state.detail || state.page) return '';
  return `<div class="cta"><div class="cta-row">
    <button class="cta-main" type="button" data-act="cta-quote">${icon('cam')}手持ちの査定合計を出す</button>
    <button class="cta-hist" type="button" data-act="hist-sheet">${icon('history')}<span>履歴</span></button>
  </div></div>`;
}

function sectionHead(title, iconName, moreLabel, moreAct, moreAttr) {
  return `<div class="section-head">
    <div class="section-title"><span class="ic">${icon(iconName)}</span>${esc(title)}</div>
    ${moreLabel ? `<button class="more" type="button" data-act="${moreAct}" ${moreAttr || ''}>${esc(moreLabel)}${icon('chevron')}</button>` : ''}
  </div>`;
}

/* ---------------- home ---------------- */

function shortcutsHtml() {
  const items = [
    { label: 'PSA10', ico: '💎', bg: '#eef4ff', act: 'shortcut', mode: 'psa' },
    { label: 'サヤ取り', ico: '📈', bg: 'var(--red-soft)', act: 'shortcut', mode: 'arb' },
    { label: 'BOX買取', ico: '📦', bg: '#e9f7ee', act: 'shortcut', mode: 'box' },
    { label: '価格差', ico: '📊', bg: '#fdf3e6', act: 'shortcut', mode: 'gap' },
    { label: '店舗一覧', ico: '🏪', bg: '#fdf3e6', act: 'tab', tab: 'stores' },
    { label: 'お気に入り', ico: '❤️', bg: '#fdeaf3', act: 'tab', tab: 'favs' },
    { label: '見積もり', ico: '🧮', bg: '#eaf2ff', act: 'tab', tab: 'quote' },
    { label: '全カード', ico: '🔍', bg: '#f1ecff', act: 'shortcut', mode: 'card' }
  ];
  return `<div class="shortcuts" style="grid-template-columns:repeat(4,1fr)">${items.map((it) => `
    <button class="shortcut" type="button" data-act="${it.act}" ${it.mode ? `data-mode="${it.mode}"` : ''} ${it.tab ? `data-tab="${it.tab}"` : ''}>
      <span class="tile" style="background:${it.bg}">${it.ico}</span>
      <span>${it.label}</span>
    </button>`).join('')}</div>`;
}

function latestSetHtml() {
  const sets = latestSets();
  if (!sets.length) return '';
  return `<div class="latest-sets">
    <div class="ls-head"><span class="ic">🔥</span>最新弾</div>
    <div class="chips" style="padding:0">${sets.map((ls) => {
    const { cards, boxes } = setItems(ls);
    const n = cards.length + boxes.length;
    return `<button class="latest-btn" type="button" data-act="set-page" data-key="${esc(ls.code || ls.boxId)}">
        <span class="lb-ico">🆕</span>
        <span class="lb-txt">${esc(ls.label)}${ls.code ? `【${esc(ls.code)}】` : ''} <b>${n}件</b></span>
        ${icon('chevron', 'chev')}
      </button>`;
  }).join('')}</div>
  </div>`;
}

function gapPill(g) {
  return `<span class="gap-pill">差額 ${yen(g.diff)} · ${g.stores}店</span>`;
}

function homeGapHtml() {
  const rows = gapRows('all').slice(0, 6);
  const head = sectionHead('価格差ランキング', 'chart', 'すべて見る', 'shortcut', 'data-mode="gap"');
  if (!rows.length) {
    return `<section class="section">
      ${head}
      <div class="empty">2店舗以上で買取価格がある商品はまだ見つかっていません〜🍀</div>
    </section>`;
  }
  return `<section class="section">
    ${head}
    <div class="rail">${rows.map(({ kind, item, g, p }, i) => `
      <button class="rank-card gap-card" type="button" data-act="detail" data-kind="${kind}" data-id="${esc(item.id)}">
        <span class="rank-num">${i + 1}</span>
        ${thumb(item, kind)}
        <span class="rank-name">${esc(item.name)} ${esc(item.rarity || '')}</span>
        <span><span class="price">${yen(p ? p.price : null)}</span></span>
        ${gapPill(g)}
      </button>`).join('')}</div>
  </section>`;
}

function homeGuaranteeHtml() {
  const ids = guaranteeStoreIds();
  if (!ids.length) return '';
  const rows = ids.map((id) => {
    const s = storeById(id);
    if (!s) return '';
    const list = guaranteesFor(id).slice().sort((a, b) => b.amount - a.amount);
    const top = list[0];
    return `<button class="g-row" type="button" data-act="store" data-id="${esc(id)}">
      ${avatar(s)}
      <span class="g-main">
        <span class="g-name">${esc(s.short || s.name)}</span>
        <span class="g-label">${esc(top.label)} <b>${yen(top.amount)}〜</b>${list.length > 1 ? `<span class="g-more">ほか${list.length - 1}種</span>` : ''}</span>
      </span>
      <span class="g-date">${esc(md(top.asOf))}確認</span>
      ${icon('chevron', 'chev')}
    </button>`;
  }).join('');
  return `<section class="section">
    ${sectionHead('最低保証まとめ', 'verify', 'すべて見る', 'guarantee-page')}
    <div class="panel">${rows}</div>
    <p class="hint">お店が公式に告知している「このレアリティなら最低この金額」だけを載せています。条件外は減額・対象外になるので、売る前に店頭で確認してくださいね🌸</p>
  </section>`;
}

function noticeCardHtml() {
  const notices = (state.data.meta.notices || []).filter((x) => !x.game || x.game === state.game);
  if (!notices.length) return '';
  const n = notices[0];
  return `<div class="notice-card">
    <div class="notice-head"><span class="ic">📣</span><span class="t">店舗からのお知らせ</span><span class="c">1/${notices.length}</span>
      <button class="more" type="button" data-act="tab" data-tab="stores">すべて見る${icon('chevron')}</button></div>
    <button class="notice-body" type="button" data-act="tab" data-tab="stores" style="width:100%;text-align:left">
      <span class="notice-thumb">${GAME_ICON[state.game] || '🎴'}</span>
      <span class="notice-text">
        <span class="notice-title">${esc(n.title)}</span>
        <span class="notice-sub">${esc(n.body)}</span>
      </span>
      ${icon('chevron', 'chev')}
    </button>
  </div>`;
}

function homeRankingHtml() {
  const cond = 'sealed';
  const boxes = boxesFor(state.game)
    .map((b) => ({ b, p: bestBuy(b, cond) }))
    .filter((x) => x.p)
    .sort((a, b) => String(b.b.release || '').localeCompare(String(a.b.release || '')));
  if (!boxes.length) return '';
  return `<section class="section">
    ${sectionHead('今日のBOX買取（発売順）', 'box', 'すべて見る', 'shortcut', 'data-mode="box"')}
    <div class="rail">${boxes.map(({ b, p }) => `
      <button class="rank-card" type="button" data-act="detail" data-kind="box" data-id="${esc(b.id)}">
        ${b.release ? `<span class="rank-num">${esc(b.release.slice(2, 7).replace('-', '/'))}</span>` : ''}
        ${thumb(b, 'box')}
        <span class="rank-name">${esc(b.name)}</span>
        <span><span class="price">${yen(p.price)}</span></span>
        <span class="sub">買取最高・${storeCountCond(b, cond)}店舗</span>
      </button>`).join('')}</div>
  </section>`;
}

function homeArbHtml() {
  const rows = cardsFor(state.game).map((c) => ({ c, a: arbOf(c) })).filter((x) => x.a && x.a.diff > 0)
    .sort((a, b) => b.a.diff - a.a.diff).slice(0, 6);
  if (!rows.length) {
    return `<section class="section">
      ${sectionHead('サヤ取り候補', 'coin', 'すべて見る', 'shortcut', 'data-mode="arb"')}
      <div class="empty">${state.game === 'onepiece' ? 'ワンピースのシングル価格はまだ未登録なんです。<br>検索タブの「BOX」でBOX買取を見てみてくださいね🌸' : 'サヤ取り候補はまだありません〜🌸'}</div>
    </section>`;
  }
  return `<section class="section">
    ${sectionHead('サヤ取り候補', 'coin', 'すべて見る', 'shortcut', 'data-mode="arb"')}
    <div class="rail">${rows.map(({ c, a }) => `
      <button class="rank-card" type="button" data-act="detail" data-kind="card" data-id="${esc(c.id)}">
        <span class="rank-tag">+${yen(a.diff)}</span>
        ${thumb(c, 'card')}
        <span class="rank-name">${esc(c.name)} ${esc(c.rarity || '')}</span>
        <span><span class="price">${yen(a.buy.price)}</span></span>
        <span class="sub">${esc((storeById(a.buy.storeId) || {}).short || '')} 買取</span>
      </button>`).join('')}</div>
  </section>`;
}

function homeSellHtml() {
  const rows = cardsFor(state.game)
    .map((c) => ({ c, s: cheapestSell(c) }))
    .filter((x) => x.s)
    .sort((a, b) => a.s.price - b.s.price)
    .slice(0, 6);
  if (!rows.length) return '';
  return `<section class="section">
    ${sectionHead('お得な販売価格', 'tag', 'すべて見る', 'shortcut', 'data-mode="card"')}
    <div class="rail">${rows.map(({ c, s }) => `
      <button class="rank-card" type="button" data-act="detail" data-kind="card" data-id="${esc(c.id)}">
        ${thumb(c, 'card')}
        <span class="rank-name">${esc(c.name)} ${esc(c.rarity || '')}</span>
        <span><span class="price">${yen(s.price)}</span></span>
        <span class="sub">${esc((storeById(s.storeId) || {}).short || '')} 販売${s.cond ? '・' + esc(s.cond) : ''}</span>
      </button>`).join('')}</div>
  </section>`;
}

/* はなちゃんの今日の一言：data.json の実データから毎回組み立てる */
function todayPicks() {
  const picks = [];
  const seen = {};
  const latest = latestSets()[0];
  if (latest && latest.boxId) {
    const b = findItem('box', latest.boxId);
    const o = b ? bestBuy(b, 'sealed') : null;
    if (b && o) { picks.push({ item: b, o }); seen[b.id] = true; }
  }
  const top = boxesFor(state.game)
    .map((b) => ({ b, o: bestBuy(b, 'sealed') }))
    .filter((x) => x.o && !seen[x.b.id])
    .sort((a, b) => b.o.price - a.o.price)[0];
  if (top) picks.push({ item: top.b, o: top.o });
  if (state.game === 'onepiece') picks.sort((a, b) => b.o.price - a.o.price);
  return picks;
}

function todayLineHtml() {
  const picks = todayPicks();
  if (!picks.length) return '';
  const latest = latestSets()[0];
  const storeN = storesFor(state.game).length;
  const boxN = boxesFor(state.game).length;
  const upd = md(String((state.data.meta || {}).updatedAt || '').slice(0, 10));
  const named = picks.map(({ item, o }) => {
    const s = storeById(o.storeId) || {};
    return `『${item.name}（${s.short || ''} ${yen(o.price)}）』`;
  }).join('');
  const lead = state.game === 'onepiece'
    ? `ワンピは${named}が高値ですっ✨`
    : `今日のイチオシは${named}あたりがアツいですよ〜🌸`;
  const chips = picks.map(({ item, o }) => {
    const s = storeById(o.storeId) || {};
    return `<button class="hc-chip" type="button" data-act="detail" data-kind="box" data-id="${esc(item.id)}">
        <span>${esc(item.name)}</span><span class="cp">${esc(s.short || '')}</span><b>${yen(o.price)}</b>
      </button>`;
  }).join('');
  const more = latest
    ? `<button class="hc-more" type="button" data-act="set-page" data-key="${esc(latest.code || latest.boxId)}">最新弾「${esc(latest.label)}」をのぞく${icon('chevron')}</button>`
    : '';
  return `<div class="hana-card">
    <img class="hc-mascot" src="assets/mascot-96.png" alt="はなちゃん" width="48" height="48">
    <div class="hc-body">
      <div class="hc-title">🌸 はなちゃんの今日の一言</div>
      <p class="hc-text">${esc(lead)}</p>
      <div class="hc-chips">${chips}</div>
      <div class="hc-foot"><span>全${storeN}店舗・${boxN}BOXを比較中（${esc(upd)} 更新）</span></div>
      ${more}
    </div>
  </div>`;
}

function homePsaHtml() {
  const all = psaFor(state.game);
  if (!all.length) {
    return `<section class="section">
      ${sectionHead('PSA10 買取ランキング', 'chart', 'すべて見る', 'shortcut', 'data-mode="psa"')}
      <div class="empty">${state.game === 'onepiece' ? 'ワンピのPSA10買取表はまだないみたいです〜💎' : 'PSA10の買取表はまだ登録がないみたいです〜💎'}</div>
    </section>`;
  }
  const band = state.psaBand;
  const rows = psaRanking(all).filter((c) => { const b = bestBuy(c); return b && inBand(b.price, band); }).slice(0, 8);
  const gaps = psaGapRows(all, band).slice(0, 5);
  const buyHead = sectionHead('PSA10 買取ランキング', 'chart', 'すべて見る', 'shortcut', `data-mode="psa" data-psa-sort="price" data-psa-band="${band}"`);
  const gapHead = sectionHead('PSA10 価格差ランキング', 'coin', 'すべて見る', 'shortcut', `data-mode="psa" data-psa-sort="gap" data-psa-band="${band}"`);
  const buyHtml = rows.length
    ? `<div class="rail">${rows.map((c, i) => {
      const b = bestBuy(c);
      const s = storeById(b.storeId) || {};
      return `<button class="rank-card psa-card" type="button" data-act="detail" data-kind="psa" data-id="${esc(c.id)}">
        <span class="rank-num">${i + 1}</span>
        ${thumb(c, 'psa')}
        <span class="rank-name">${esc(c.name)}</span>
        <span><span class="price">${yen(b.price)}</span></span>
        <span class="sub">${esc(s.short || '')}・PSA10</span>
      </button>`;
    }).join('')}</div>`
    : `<div class="empty">この価格帯のPSA10はまだ登録がないみたいです〜💎<br>価格帯を広げてみてくださいね</div>`;
  const gapHtml = gaps.length
    ? `<div class="panel">${gaps.map(gapRowHtml).join('')}</div>`
    : `<div class="empty">この価格帯で2店以上の価格差があるPSA10はまだないみたいです〜<br>${state.scope === 'aichi' ? '愛知の店でこの価格帯のPSA10を2店以上が公開しているものはまだないみたいです。「🗾 全国」に切り替えると郵送・秋葉原の店も並びます💎' : '価格帯を変えてみてください💎'}</div>`;
  return `<section class="section">
    ${buyHead}
    ${psaBandChipsHtml()}
    ${buyHtml}
    <p class="hint">価格帯をタップすると、買取ランキングと価格差ランキングの両方が切り替わります💎</p>
    ${gapHead}
    ${gapHtml}
    <p class="hint">PSA10（鑑定品）の買取価格です。ケースのキズ・日焼け・旧ラベルなどで減額・対象外になることがあるので、売る前に各店の最新表で確認してくださいね💎</p>
  </section>`;
}

function checkerTrendsHtml() {
  const t = state.data.checkerTrends;
  if (!t || state.scope !== 'all') return '';
  const list = t[state.game] || [];
  if (!list.length) return '';
  const gameLabel = state.game === 'onepiece' ? 'ワンピ' : 'ポケカ';
  return `<section class="section">
    ${sectionHead(`買取チェッカー 急上昇TOP10（${gameLabel}）`, 'chart')}
    <div class="panel trend-panel">
      ${list.map((x) => `<a class="trend-row" href="${esc(t.sourceUrl)}" target="_blank" rel="noopener noreferrer">
        <span class="tr-rank">${x.rank}</span>
        <span class="tr-main"><span class="tr-name">${esc(x.name)}</span><span class="tr-meta">${x.storesUp}店が値上げ${x.changePct != null ? `・前日比 +${x.changePct}%` : ''}</span></span>
        <span class="tr-price">${yen(x.price)}<small>最高</small></span>
      </a>`).join('')}
    </div>
    <p class="hint">出典: ${esc(t.source)}（${esc(t.sourceUrl)}）・${esc(String(t.fetchedAt).slice(0, 16).replace('T', ' '))}取得。${esc(t.note)}</p>
  </section>`;
}

/* 愛知表示のときに全国へ誘導するボタン */
function scopeSwitchBtn(label) {
  return `<button class="btn scope-cta" type="button" data-act="scope" data-scope="all">🗾 ${esc(label || '全国に切り替える')}${icon('chevron')}</button>`;
}

function screenHome() {
  return `${todayLineHtml()}
    ${shortcutsHtml()}
    ${latestSetHtml()}
    ${checkerTrendsHtml()}
    ${noticeCardHtml()}
    ${homeRankingHtml()}
    ${homePsaHtml()}
    ${homeGapHtml()}
    ${homeGuaranteeHtml()}
    ${homeArbHtml()}
    ${homeSellHtml()}
    <p class="hint">${esc(state.data.meta.disclaimer)}</p>`;
}

/* ---------------- search ---------------- */

function cardsFiltered() {
  const q = state.query.trim().toLowerCase();
  return cardsFor(state.game)
    .filter((c) => state.setFilter === 'all' || c.set === state.setFilter)
    .filter((c) => !q || [c.name, c.code, c.set, c.rarity].filter(Boolean).some((v) => String(v).toLowerCase().includes(q)))
    .filter((c) => hasScopedBuy(c))
    .filter((c) => { const p = bestBuy(c); return inBand(p ? p.price : null); })
    .sort((a, b) => {
      const pa = bestBuy(a); const pb = bestBuy(b);
      return (pb ? pb.price : -1) - (pa ? pa.price : -1);
    });
}
function boxesFiltered() {
  const q = state.query.trim().toLowerCase();
  return boxesFor(state.game)
    .filter((b) => !q || [b.name, b.release].filter(Boolean).some((v) => String(v).toLowerCase().includes(q)))
    .filter((b) => hasScopedBuy(b, boxCond()))
    .filter((b) => { const p = bestBuy(b, boxCond()); return inBand(p ? p.price : null); })
    .sort((a, b) => {
      // 発売日の新しい順（data.json の boxes 順と同じ）。同発売日は data.json の並びのまま
      const ra = a.release || ''; const rb = b.release || '';
      return rb.localeCompare(ra);
    });
}

function psaFiltered() {
  const q = state.query.trim().toLowerCase();
  const list = psaFor(state.game)
    .filter((c) => !q || [c.name, c.code, c.rarity, c.set, c.note].filter(Boolean).some((v) => String(v).toLowerCase().includes(q)))
    .filter((c) => hasScopedBuy(c))
    .filter((c) => { const p = bestBuy(c); return inBand(p ? p.price : null, state.psaBand); });
  if (state.psaSort === 'gap') {
    return list
      .map((c) => ({ c, g: buySpread(c), p: bestBuy(c) }))
      .filter((x) => x.g && x.g.diff > 0)
      .sort((a, b) => b.g.diff - a.g.diff)
      .map((x) => x.c);
  }
  return list.sort((a, b) => {
    const pa = bestBuy(a); const pb = bestBuy(b);
    return (pb ? pb.price : -1) - (pa ? pa.price : -1);
  });
}

function psaRanking(list) {
  return list.slice().sort((a, b) => {
    const pa = bestBuy(a); const pb = bestBuy(b);
    return (pb ? pb.price : -1) - (pa ? pa.price : -1);
  });
}

function gapRowHtml({ kind, item, g, p }) {
  const hi = storeById(g.hi.storeId) || {};
  const lo = storeById(g.lo.storeId) || {};
  return `<button class="list-row" type="button" data-act="detail" data-kind="${kind}" data-id="${esc(item.id)}">
    ${thumb(item, kind)}
    <span class="list-main">
      <span class="list-name">${esc(item.name)} ${esc(item.rarity || '')}</span>
      <span class="list-meta">${esc(hi.short || '')} ${yen(g.hi.price)} ↔ ${esc(lo.short || '')} ${yen(g.lo.price)}</span>
    </span>
    <span class="list-right"><span class="price">${yen(p ? p.price : null)}</span>${gapPill(g)}</span>
    ${icon('chevron', 'chev')}
  </button>`;
}

function listMeta(kind, item) {
  if (kind === 'box') return ['BOX', `${storeCountCond(item, boxCond())}店舗`].join('・');
  if (kind === 'psa') return ['PSA10', item.rarity, item.code, storeCount(item) ? `${storeCount(item)}店舗` : '']
    .filter((v) => v && String(v).trim() && v !== '—').join('・');
  return [item.rarity, item.code]
    .filter((v) => v && String(v).trim() && v !== '—')
    .map((v) => String(v).trim())
    .join('・');
}

function detailSub(item, isBox) {
  if (isBox) return item.release ? `${String(item.release).replace(/-/g, '/')} 発売` : '';
  return item.set || '';
}

function listRow(kind, item) {
  const buy = kind === 'box' ? bestBuy(item, state.game === 'pokeca' ? state.boxCond : 'sealed') : bestBuy(item);
  const st = buy ? storeById(buy.storeId) : null;
  const m = kind === 'psa' ? { m: null } : marketOf(item);
  const sp = kind === 'psa' ? buySpread(item) : null;
  return `<button class="list-row" type="button" data-act="detail" data-kind="${kind}" data-id="${esc(item.id)}">
    ${thumb(item, kind)}
    <span class="list-main">
      <span class="list-name">${kind === 'psa' ? '<span class="psa-badge">PSA10</span>' : ''}${esc(item.name)}</span>
      <span class="list-meta">${listMeta(kind, item)}${m.m ? `・メルカリ ${yen(m.m)}` : ''}</span>
      ${sp && sp.diff > 0 ? gapPill(sp) : ''}
    </span>
    <span class="list-right"><span class="price">${buy ? yen(buy.price) : '—'}</span><span class="sub">${st ? esc(st.short) : '未登録'}</span></span>
    ${icon('chevron', 'chev')}
  </button>`;
}

function arbRow(card) {
  const a = arbOf(card);
  if (!a) return '';
  const ss = storeById(a.sell.storeId) || {}; const bs = storeById(a.buy.storeId) || {};
  const rate = a.sell.price > 0 ? Math.round((a.diff / a.sell.price) * 100) : 0;
  return `<button class="list-row" type="button" data-act="detail" data-kind="card" data-id="${esc(card.id)}">
    ${thumb(card, 'card')}
    <span class="list-main">
      <span class="list-name">${esc(card.name)} ${esc(card.rarity || '')}</span>
      <span class="list-meta">${esc(ss.short || '')} ${yen(a.sell.price)} → ${esc(bs.short || '')} ${yen(a.buy.price)}・約${rate}%</span>
    </span>
    <span class="list-right"><span class="price">+${yen(a.diff)}</span><span class="sub">差額</span></span>
    ${icon('chevron', 'chev')}
  </button>`;
}

function searchResultsHtml() {
  if (state.mode === 'psa') {
    const list = psaFiltered();
    if (!list.length) {
      return `<div class="empty">${state.psaSort === 'gap'
        ? `この価格帯で2店以上の価格差があるPSA10はまだないみたいです…<br>${state.scope === 'aichi' ? '「🗾 全国」に切り替えると郵送・秋葉原のPSA10も比べられます💎' : '「最高買取順」や価格帯を変えてみてくださいね💎'}`
        : 'PSA10の買取価格がまだないみたいです…<br>キーワードや価格帯を変えてみてくださいね💎'}</div>`;
    }
    return list.map((c) => listRow('psa', c)).join('');
  }
  if (state.mode === 'card') {
    const list = cardsFiltered();
    if (!list.length) {
      return `<div class="empty">${state.game === 'onepiece'
        ? 'ワンピースのシングル価格はまだ未登録なんです。<br>「BOX」に切り替えると、主要BOXの買取を比べられますよ🌸'
        : 'あれっ、見つかりませんでした…！<br>別のキーワードや価格帯で探してみてくださいね🔍'}${state.query ? `<br><small>「${esc(state.query)}」</small>` : ''}${state.scope === 'aichi' ? `<br><br>郵送・秋葉原の店も含めて探す？<br>${scopeSwitchBtn('全国の店も含めて探す')}` : ''}</div>`;
    }
    return list.map((c) => listRow('card', c)).join('');
  }
  if (state.mode === 'box') {
    const list = boxesFiltered();
    if (!list.length) return `<div class="empty">あれっ、BOXが見つかりませんでした…！<br>キーワードを変えてみてくださいね🔍${state.scope === 'aichi' ? `<br><br>郵送・秋葉原の店も含めて探す？<br>${scopeSwitchBtn('全国の店も含めて探す')}` : ''}</div>`;
    return list.map((b) => listRow('box', b)).join('');
  }
  if (state.mode === 'gap') {
    const rows = gapRows();
    if (!rows.length) return `<div class="empty">この価格帯に合う商品はありませんでした〜。<br>価格帯をゆるめてみてください🌸${state.scope === 'aichi' ? `<br><br>${scopeSwitchBtn('全国の店も含めて探す')}` : ''}</div>`;
    return rows.map(gapRowHtml).join('');
  }
  const rows = cardsFor(state.game).map((c) => ({ c, a: arbOf(c) })).filter((x) => x.a && x.a.diff >= state.minDiff).sort((a, b) => b.a.diff - a.a.diff);
  if (!rows.length) return `<div class="empty">${state.game === 'onepiece' ? 'ワンピースのシングルはまだデータがないんです〜' : '条件に合うサヤ取り候補はありませんでした〜🌸'}</div>`;
  return rows.map((x) => arbRow(x.c)).join('');
}

function resultCountText() {
  const n = state.mode === 'card' ? cardsFiltered().length
    : state.mode === 'box' ? boxesFiltered().length
      : state.mode === 'psa' ? psaFiltered().length
        : state.mode === 'gap' ? gapRows().length
          : cardsFor(state.game).filter((c) => { const a = arbOf(c); return a && a.diff >= state.minDiff; }).length;
  const order = state.mode === 'arb' ? '仕入れ→買取の差額順'
    : state.mode === 'box' ? 'BOXの発売新しい順'
      : state.mode === 'psa' ? (state.psaSort === 'gap' ? 'PSA10の価格差順' : 'PSA10の最高買取順')
        : state.mode === 'gap' ? '価格差の大きい順' : '最高買取の高い順';
  return `${n}件・${order}`;
}

function screenSearch() {
  const sets = [];
  cardsFor(state.game).forEach((c) => { if (!sets.includes(c.set)) sets.push(c.set); });
  const showSets = state.mode === 'card' && sets.length > 1;
  const chips = showSets
    ? `<div class="chips">${[`<button class="chip" type="button" data-act="set-filter" data-set="all" aria-pressed="${state.setFilter === 'all'}">すべて</button>`]
      .concat(sets.map((s) => `<button class="chip" type="button" data-act="set-filter" data-set="${esc(s)}" aria-pressed="${state.setFilter === s}">${esc(s.replace('サンプル枠（弾は未登録）', 'サンプル枠'))}</button>`)).join('')}</div>`
    : '';
  const diffChips = state.mode === 'arb'
    ? `<div class="chips">${[0, 300, 1000, 5000].map((v) => `<button class="chip" type="button" data-act="min-diff" data-v="${v}" aria-pressed="${state.minDiff === v}">${v === 0 ? 'すべて' : '+' + num(v) + '円以上'}</button>`).join('')}</div>`
    : '';
  const boxCond = state.mode === 'box' && state.game === 'pokeca'
    ? `<div class="chips">
        <button class="chip" type="button" data-act="box-cond" data-cond="sealed" aria-pressed="${state.boxCond === 'sealed'}">シュリンク有</button>
        <button class="chip" type="button" data-act="box-cond" data-cond="opened" aria-pressed="${state.boxCond === 'opened'}">シュリンク無</button>
      </div>` : '';
  const bandChips = state.mode === 'psa'
    ? psaBandChipsHtml()
    : ['card', 'box', 'gap'].includes(state.mode)
      ? `<div class="chips">${BANDS.map((b) => `<button class="chip" type="button" data-act="band" data-band="${b.id}" aria-pressed="${state.band === b.id}">${b.id === 'all' ? 'すべての価格' : b.label}</button>`).join('')}</div>`
      : '';
  const psaSortChips = state.mode === 'psa' ? psaSortChipsHtml() : '';
  return `<div class="searchbar">
      <div class="search-input-wrap">
        ${icon('search', 'mag')}
        <input class="search-input" id="query" type="search" inputmode="search" autocomplete="off" placeholder="カード・BOX・PSA10を調べる🔍" value="${esc(state.query)}" aria-label="検索">
        ${state.query ? `<button class="search-clear" type="button" data-act="clear-query" aria-label="クリア">✕</button>` : ''}
      </div>
    </div>
    <div class="seg3 five" role="tablist">
      <button type="button" role="tab" data-act="mode" data-mode="card" aria-selected="${state.mode === 'card'}">カード</button>
      <button type="button" role="tab" data-act="mode" data-mode="box" aria-selected="${state.mode === 'box'}">BOX</button>
      <button type="button" role="tab" data-act="mode" data-mode="psa" aria-selected="${state.mode === 'psa'}">PSA10</button>
      <button type="button" role="tab" data-act="mode" data-mode="gap" aria-selected="${state.mode === 'gap'}">価格差</button>
      <button type="button" role="tab" data-act="mode" data-mode="arb" aria-selected="${state.mode === 'arb'}">サヤ取り</button>
    </div>
    ${chips}${bandChips}${psaSortChips}${diffChips}${boxCond}
    <div class="count-line" id="countLine">${resultCountText()}</div>
    <div class="panel" id="searchResults" style="margin-bottom:14px">${searchResultsHtml()}</div>`;
}

/* ---------------- favorites ---------------- */

function screenFavs() {
  const keys = favsNow();
  const items = keys.map((k) => { const { kind, id } = parseKey(k); return { kind, item: findItem(kind, id) }; }).filter((x) => x.item);
  if (!items.length) {
    return `<div class="empty" style="margin-top:16px">まだお気に入りがありません🌸<br><br>気になるカードに♡をつけておくと、<br>ここでまとめて見られますよ〜</div>`;
  }
  const rows = items.map(({ kind, item }) => {
    const buy = kind === 'box' ? bestBuy(item, 'sealed') : bestBuy(item);
    return `<div style="display:flex;align-items:center">
      <div style="flex:1;min-width:0">${listRow(kind, item)}</div>
      <button class="mini" type="button" data-act="fav" data-kind="${esc(kind)}" data-id="${esc(item.id)}" style="flex:none;margin:0 10px 0 0;padding:8px 10px">解除</button>
    </div>`;
  }).join('');
  return `<div class="count-line">♡ ${items.length}件を保存中</div><div class="panel" style="margin-top:10px">${rows}</div>`;
}

/* ---------------- quote (手持ち見積もり) ---------------- */

function priceAt(item, storeId, cond) {
  let list = buyOffers(item).filter((o) => o.storeId === storeId);
  if (item.offers.some((o) => o.type === 'buy' && o.cond === 'sealed')) {
    list = list.filter((o) => (o.cond || 'sealed') === (cond === 'opened' ? 'opened' : 'sealed'));
  }
  return list.length ? Math.max.apply(null, list.map((o) => o.price)) : null;
}

function quoteTotals() {
  const list = holdingsNow();
  const rows = storesFor(state.game).map((s) => {
    let total = 0; let covered = 0; let units = 0;
    list.forEach((h) => {
      const item = findItem(h.kind, h.id);
      if (!item) return;
      const p = priceAt(item, s.id, h.cond);
      if (p != null) { total += p * h.qty; covered += 1; units += h.qty; }
    });
    return { store: s, total, covered, units };
  });
  return { list, rows };
}

function holdRow(h, idx) {
  const item = findItem(h.kind, h.id);
  if (!item) return '';
  const buy = bestBuy(item, h.kind === 'box' ? h.cond : undefined);
  return `<div class="hold-row">
    ${thumb(item, h.kind)}
    <div class="hold-main">
      <div class="hold-name">${esc(item.name)}</div>
      <div class="hold-meta">${h.kind === 'box' ? `BOX・${h.cond === 'opened' ? 'シュリンク無' : 'シュリンク有'}` : 'カード'}・最高 ${buy ? yen(buy.price) : '—'}</div>
      ${h.kind === 'box' ? `<button class="cond-btn" type="button" data-act="hold-cond" data-idx="${idx}">${h.cond === 'opened' ? 'シュリンク有で計算' : 'シュリンク無で計算'}</button>` : ''}
    </div>
    <div class="qty">
      <button type="button" data-act="qty-minus" data-idx="${idx}" aria-label="減らす">−</button>
      <span class="n">${h.qty}</span>
      <button type="button" data-act="qty-plus" data-idx="${idx}" aria-label="増やす">＋</button>
      <button type="button" data-act="qty-del" data-idx="${idx}" aria-label="削除" style="font-size:12px;color:#8a8a8e">✕</button>
    </div>
  </div>`;
}

function screenQuote() {
  const { list, rows } = quoteTotals();
  const full = rows.filter((r) => list.length > 0 && r.covered === list.length && r.total > 0).sort((a, b) => b.total - a.total);
  const ranked = rows.slice().sort((a, b) => (b.covered - a.covered) || (b.total - a.total));
  const best = full[0] || ranked.find((r) => r.total > 0) || null;

  let mTotal = 0; let mUnits = 0; let sTotal = 0; let sUnits = 0; let units = 0;
  list.forEach((h) => {
    const item = findItem(h.kind, h.id);
    if (!item) return;
    units += h.qty;
    const { m, s } = marketOf(item);
    if (m) { mTotal += Math.floor(m * 0.9) * h.qty; mUnits += h.qty; }
    if (s) { sTotal += s * h.qty; sUnits += h.qty; }
  });

  const options = [
    `<optgroup label="BOX">${boxesFor(state.game).map((b) => `<option value="box:${esc(b.id)}">${esc(b.name)}</option>`).join('')}</optgroup>`,
    cardsFor(state.game).length ? `<optgroup label="カード">${cardsFor(state.game).map((c) => `<option value="card:${esc(c.id)}">${esc(c.name)}${c.rarity ? ' ' + esc(c.rarity) : ''}</option>`).join('')}</optgroup>` : ''
  ].join('');

  const hero = `<div class="hero">
    <div class="k">${best ? `いま売るなら ${esc(best.store.name)}` : '手持ちを入れると、査定合計を出しますね'}</div>
    <div class="v">${best ? yen(best.total) : '—'}</div>
    <div class="s">${best ? `${best.units}点・全${list.length}種類` : '下の「追加」からBOX・カードを入れてくださいね'}</div>
    <div class="row">
      <span>メルカリ手取り ${mUnits ? yen(mTotal) : '—'}</span>
      <span>スニダン ${sUnits ? yen(sTotal) : '—'}</span>
      <span>${full.length ? '全点OK ' + full.length + '店' : '全点OKの店なし'}</span>
    </div>
  </div>`;

  const totals = ranked.filter((r) => r.total > 0).map((r) => `
    <div class="total-row${best && r.store.id === best.store.id ? ' top' : ''}">
      <div>
        <div class="total-name">${esc(r.store.short)}${best && r.store.id === best.store.id ? '<span class="crown">いちばん高い</span>' : ''}</div>
        <div class="total-meta">${esc(r.store.areaKey || r.store.area)}・対応 ${r.covered}/${list.length}種${r.covered < list.length ? '（未対応あり）' : ''}</div>
      </div>
      <div class="total-amt">${yen(r.total)}</div>
    </div>`).join('');

  return `${hero}
    ${best ? '<div class="done-note">査定合計が出ました！これで売るお店バッチリですね✨</div>' : ''}
    <section class="section">
      ${sectionHead('手持ちのBOX・カード', 'calc', list.length ? 'すべて消す' : '', 'hold-clear')}
      <div class="panel">
        ${list.map(holdRow).filter(Boolean).join('') || '<div class="empty">まだ手持ちが入っていません🌸<br>下の「追加」から入れるか、「サンプルを入れる」で試せますよ</div>'}
        ${list.length ? '' : ''}
        <div class="hold-actions">
          <button class="btn" type="button" data-act="hold-sample">サンプルを入れる</button>
        </div>
        <div class="add-form">
          <select id="addSelect" aria-label="追加するBOX・カード">${options}</select>
          <button type="button" data-act="hold-add">追加</button>
        </div>
      </div>
    </section>
    <section class="section">
      ${sectionHead('店ごとの査定合計', 'building')}
      <div class="panel">${totals || '<div class="empty">手持ちを入れると、お店ごとの合計が出ますよ🌸</div>'}</div>
      <p class="hint">買取価格が登録されている店だけで計算しています。メルカリは販売手数料10%を引いた概算（送料別）。${esc(state.data.meta.marketNote)}</p>
    </section>`;
}

/* ---------------- stores & settings ---------------- */

function screenStores() {
  const stores = storesFor(state.game).map((s) => `
    <div class="store-row">
      ${avatar(s)}
      <button class="sr-main" type="button" data-act="store" data-id="${esc(s.id)}">
        <span class="sr-name">${esc(s.name)}</span>
        <span class="sr-meta">${esc(s.areaKey)}・${esc(s.hours)}<br>買取表更新: ${esc(md(s.lastChecked))}</span>
        <span class="store-tags">${(s.methods || []).map((m) => `<span class="tag2 pink">${esc(m)}</span>`).join('')}</span>
        <span class="sr-more">この店の買取一覧 ${icon('chevron', 'chev')}</span>
      </button>
      <div class="sr-links">
        <a class="mini x" href="https://x.com/${esc(s.x)}" target="_blank" rel="noopener noreferrer">X</a>
        <a class="mini" href="${esc(xBuyUrl(s.id))}" target="_blank" rel="noopener noreferrer">買取表</a>
        <a class="mini" href="${esc(mapUrl(s))}" target="_blank" rel="noopener noreferrer">地図</a>
      </div>
    </div>`).join('');

  const notices = (state.data.meta.notices || []).map((n) => `
    <div class="notice-row">
      <div class="n-title">${esc(n.title)}</div>
      <div class="n-body">${esc(n.body)}</div>
      <div class="n-date">${esc(n.shop)}・${esc(md(n.date))}</div>
    </div>`).join('');

  const meta = state.data.meta;
  return `<section class="section">
      ${sectionHead(`店舗一覧（${state.scope === 'all' ? '全国' : '愛知'} ${scopedStoreCount(state.game)}店）`, 'building')}
      <div class="panel">${stores}</div>
      <p class="hint">${state.scope === 'all'
    ? '全国（郵送買取・秋葉原を含む）の店を表示中。画面上部の「📍 愛知」で愛知の店頭買取だけに絞れます。'
    : 'いまは愛知の店頭買取だけを表示しています。郵送買取・秋葉原の店は画面上部の「🗾 全国」で。'}</p>
      <p class="hint">愛知の宝島は一宮・稲沢・師勝・長久手・小牧・高蔵寺。大須店は公式の店舗一覧にありません（未確認）。</p>
    </section>
    <section class="section">
      ${sectionHead('店舗からのお知らせ', 'tag')}
      <div class="panel">${notices || '<div class="empty">お知らせはまだありません〜</div>'}</div>
    </section>
    <section class="section">
      ${sectionHead('このアプリについて', 'gear')}
      <div class="panel">
        <div class="settings-row"><span>データ更新</span><span class="val">${esc(meta.updatedAt.slice(0, 16).replace('T', ' '))}</span></div>
        <div class="settings-row"><span>収録店舗</span><span class="val">${state.data.stores.length}店</span></div>
        <div class="settings-row"><span>バージョン</span><span class="val">v${esc(meta.version)}・プロトタイプ</span></div>
        <div class="settings-row"><span>手持ちデータ</span><button class="btn ghost" type="button" data-act="hold-reset" style="padding:6px 10px">初期化</button></div>
      </div>
      <p class="hint">${esc(meta.disclaimer)}</p>
    </section>`;
}

/* ---------------- store page ---------------- */

function storeBuyOffer(item, storeId, kind) {
  let list = buyOffers(item).filter((o) => o.storeId === storeId);
  if (kind === 'box') list = list.filter((o) => (o.cond || 'sealed') === boxCond());
  return list.sort((a, b) => b.price - a.price)[0] || null;
}

/* 店舗ページを開いたとき、データがある種別を最初に表示する */
function defaultStoreKind(storeId) {
  const count = (kind) => {
    const pool = kind === 'box' ? boxesFor(state.game) : kind === 'psa' ? psaFor(state.game) : cardsFor(state.game);
    return pool.reduce((n, it) => n + (it.offers || []).filter((o) => o.type === 'buy' && o.storeId === storeId).length, 0);
  };
  // いちばん取扱いの多い種別（同数なら カード → BOX → PSA の順）で開く
  const kinds = ['card', 'box', 'psa'];
  let best = 'card';
  let bestN = 0;
  for (const k of kinds) {
    const n = count(k);
    if (n > bestN) { best = k; bestN = n; }
  }
  return best;
}

function storePageRows(kind, noBand) {
  const pool = kind === 'box' ? boxesFor(state.game) : kind === 'psa' ? psaFor(state.game) : cardsFor(state.game);
  const band = kind === 'psa' ? state.psaBand : undefined;
  return pool.map((item) => ({
    item,
    o: storeBuyOffer(item, state.page.id, kind),
    best: bestBuy(item, kind === 'box' ? boxCond() : undefined),
    sp: buySpread(item, kind === 'box' ? boxCond() : undefined)
  })).filter((x) => x.o).filter((x) => noBand || inBand(x.best ? x.best.price : x.o.price, band))
    .sort((a, b) => b.o.price - a.o.price);
}

function storeItemRow(kind, item, o, best, sp) {
  const other = best && best.storeId !== state.page.id ? storeById(best.storeId) : null;
  return `<button class="list-row" type="button" data-act="detail" data-kind="${kind}" data-id="${esc(item.id)}">
    ${thumb(item, kind)}
    <span class="list-main">
      <span class="list-name">${kind === 'psa' ? '<span class="psa-badge">PSA10</span>' : ''}${esc(item.name)} ${esc(item.rarity || '')}</span>
      <span class="list-meta">${listMeta(kind, item)}${other ? `・他店最高 ${yen(best.price)}（${esc(other.short || '')}）` : '・この店が最高'}</span>
      ${sp && sp.diff > 0 ? gapPill(sp) : ''}
    </span>
    <span class="list-right"><span class="price">${yen(o.price)}</span><span class="sub">この店の買取</span></span>
    ${icon('chevron', 'chev')}
  </button>`;
}

function guaranteeBlock(storeId, withHead) {
  const list = guaranteesFor(storeId);
  if (!list.length) return '';
  const s = storeById(storeId);
  if (!s) return '';
  const first = list[0];
  const src = first.sourceUrl || `https://x.com/${s.x}`;
  const shown = new Set();
  return `<section class="section">
    ${withHead === false ? '' : sectionHead('最低保証', 'verify')}
    <div class="panel">
      <div class="g-head">
        ${avatar(s)}
        <div class="g-head-main"><div class="g-store">${esc(s.name)}</div><div class="g-src">${esc(md(first.asOf))}時点・店の公式告知${first.note ? '・' + esc(first.note) : ''}</div></div>
        <a class="mini x" style="flex:none;padding:7px 10px" href="${esc(src)}" target="_blank" rel="noopener noreferrer">告知</a>
      </div>
      ${list.map((g) => {
    const conds = (g.conditions || []).filter((c) => { if (shown.has(c)) return false; shown.add(c); return true; });
    return `<div class="g-tier">
        <div class="g-tier-top"><span class="g-tier-label">${esc(g.label)}</span><span class="g-tier-amt">${g.amount == null ? '実施中' : yen(g.amount) + '〜'}</span></div>
        ${conds.length ? `<ul class="g-cond">${conds.map((c) => `<li>${esc(c)}</li>`).join('')}</ul>` : ''}
      </div>`;
  }).join('')}
    </div>
  </section>`;
}

function screenStorePage() {
  const s = storeById(state.page.id);
  if (!s) return '<div class="empty">お店が見つかりませんでした…</div>';
  const kind = state.storeKind;
  const rows = storePageRows(kind);
  const cards = storePageRows('card', true).length;
  const boxes = storePageRows('box', true).length;
  const psas = storePageRows('psa', true).length;
  const gCount = guaranteesFor(s.id).length;
  const bandChips = kind === 'psa'
    ? psaBandChipsHtml()
    : `<div class="chips">${BANDS.map((b) => `<button class="chip" type="button" data-act="band" data-band="${b.id}" aria-pressed="${state.band === b.id}">${b.id === 'all' ? 'すべての価格' : b.label}</button>`).join('')}</div>`;
  return `<div class="store-hero">
    <div class="sh-top">${avatar(s, 46)}
      <div class="sh-main"><div class="sh-name">${esc(s.name)}</div><div class="sh-meta">${esc(s.areaKey)}・${esc(s.hours)}</div></div>
    </div>
    <div class="sh-tags">${(s.methods || []).map((m) => `<span class="tag2 pink">${esc(m)}</span>`).join('')}<span class="tag2 gray">買取表 ${esc(md(s.lastChecked))}更新</span></div>
    ${s.address ? `<div class="sh-line">${esc(s.address)}${s.tel ? `・<a href="tel:${esc(s.tel)}">${esc(s.tel)}</a>` : ''}</div>` : ''}
    ${s.note ? `<div class="sh-note">${esc(s.note)}</div>` : ''}
    <div class="sh-links">
      <a class="mini x" href="https://x.com/${esc(s.x)}" target="_blank" rel="noopener noreferrer">X</a>
      <a class="mini" href="${esc(xBuyUrl(s.id))}" target="_blank" rel="noopener noreferrer">買取表</a>
      <a class="mini pink" href="${esc(mapUrl(s))}" target="_blank" rel="noopener noreferrer">${icon('map')}地図</a>
    </div>
  </div>
  ${guaranteeBlock(s.id)}
  <section class="section">
    ${sectionHead('この店の買取アイテム', 'tag')}
    <div class="seg3">
      <button type="button" data-act="store-kind" data-kind="box" aria-selected="${kind === 'box'}">BOX ${boxes}件</button>
      <button type="button" data-act="store-kind" data-kind="card" aria-selected="${kind === 'card'}">シングル ${cards}件</button>
      <button type="button" data-act="store-kind" data-kind="psa" aria-selected="${kind === 'psa'}">PSA10 ${psas}件</button>
    </div>
    ${bandChips}
    <div class="count-line">${rows.length}件・この店の買取が高い順</div>
    <div class="panel">${rows.length ? rows.map((r) => storeItemRow(kind, r.item, r.o, r.best, r.sp)).join('') : `<div class="empty" style="border-radius:0">このお店の${kind === 'box' ? 'BOX' : kind === 'psa' ? 'PSA10' : 'シングル'}買取はまだ登録がないみたいです…</div>`}</div>
    <p class="hint">価格は各店の買取表で確認した実データです（保証キャンペーンは最低保証まとめの条件を確認）。</p>
  </section>`;
}

function screenSetPage() {
  const ls = state.page;
  const { cards, boxes } = setItems(ls);
  const sortedCards = cards.slice().sort((a, b) => {
    const pa = bestBuy(a); const pb = bestBuy(b);
    return (pb ? pb.price : -1) - (pa ? pa.price : -1);
  }).filter((c) => hasScopedBuy(c)).filter((c) => { const p = bestBuy(c); return inBand(p ? p.price : null); });
  const boxRows = boxes.filter((b) => hasScopedBuy(b, boxCond())).filter((b) => { const p = bestBuy(b, boxCond()); return inBand(p ? p.price : null); });
  const bandChips = `<div class="chips">${BANDS.map((b) => `<button class="chip" type="button" data-act="band" data-band="${b.id}" aria-pressed="${state.band === b.id}">${b.id === 'all' ? 'すべての価格' : b.label}</button>`).join('')}</div>`;
  const boxHtml = boxRows.map((b) => {
    const p = bestBuy(b, boxCond()); const st = p ? storeById(p.storeId) : null;
    const sp = buySpread(b, boxCond());
    return `<button class="list-row" type="button" data-act="detail" data-kind="box" data-id="${esc(b.id)}">
      ${thumb(b, 'box')}
      <span class="list-main"><span class="list-name">${esc(b.name)} BOX</span><span class="list-meta">${p ? esc(st ? st.short : '') + ' 最高買取' : '買取未登録'}</span>${sp && sp.diff > 0 ? gapPill(sp) : ''}</span>
      <span class="list-right"><span class="price">${yen(p ? p.price : null)}</span><span class="sub">${sp ? sp.stores + '店比較' : ''}</span></span>
      ${icon('chevron', 'chev')}
    </button>`;
  }).join('');
  const cardHtml = sortedCards.map((c) => {
    const p = bestBuy(c); const st = p ? storeById(p.storeId) : null;
    const sp = buySpread(c);
    return `<button class="list-row" type="button" data-act="detail" data-kind="card" data-id="${esc(c.id)}">
      ${thumb(c, 'card')}
      <span class="list-main"><span class="list-name">${esc(c.name)} ${esc(c.rarity || '')}</span><span class="list-meta">${esc(c.code || '')}${p ? '・' + esc(st ? st.short : '') : ''}</span>${sp && sp.diff > 0 ? gapPill(sp) : ''}</span>
      <span class="list-right"><span class="price">${yen(p ? p.price : null)}</span><span class="sub">${sp ? sp.stores + '店比較' : ''}</span></span>
      ${icon('chevron', 'chev')}
    </button>`;
  }).join('');
  const total = sortedCards.length + boxRows.length;
  return `<div class="set-hero">
      <div class="set-hero-k">🆕 ${esc(state.game === 'onepiece' ? 'ワンピース' : 'ポケモンカード')}最新弾</div>
      <div class="set-hero-t">${esc(ls.label)}${ls.code ? `【${esc(ls.code)}】` : ''}</div>
      <div class="set-hero-s">シングル ${cards.length}件・BOX ${boxes.length}件${ls.release ? `・${esc(String(ls.release).replace(/-/g, '/'))} 発売` : ''}</div>
    </div>
    ${bandChips}
    <div class="count-line">${total}件・BOX→買取の高い順</div>
    <div class="panel">${boxHtml}${cardHtml || '<div class="empty" style="border-radius:0">この弾のシングル買取はまだ登録がないみたいです…<br>BOXの買取は上の行から見られますよ🌸</div>'}</div>
    <p class="hint">同じ弾のシングルとBOXをまとめて比較できます。行を押すと店舗別の買取ランキングへ。</p>`;
}

function screenGuaranteePage() {
  const ids = guaranteeStoreIds();
  return `<div class="page-wrap">
    <p class="page-intro">お店が公式に告知している「このレアリティなら、買取表に載っていなくても最低この金額で買い取る」保証をまとめました。条件外・上限枚数で対象外になることがあり、傷ありの扱いはお店ごと（キズ有保証あり／対象外）です。</p>
    ${ids.length ? ids.map((id) => guaranteeBlock(id, false)).join('') : '<div class="empty">確認できた最低保証はまだありません〜</div>'}
    <p class="hint">はなちゃんがお店のX・公式サイトで内容を確認できたお店だけを載せています（推測はなし）。未掲載のお店は店頭で確認してくださいね🌸</p>
  </div>`;
}

/* ---------------- detail ---------------- */

function detailOffers(item, kind) {
  let list = buyOffers(item);
  if (kind === 'box') list = list.filter((o) => (o.cond || 'sealed') === state.detailCond);
  if (state.detailMail) list = list.filter((o) => {
    const s = storeById(o.storeId);
    return s && (s.methods || []).some((m) => m.indexOf('郵送') >= 0 || m.indexOf('宅配') >= 0);
  });
  if (state.detailArea !== 'all') list = list.filter((o) => { const s = storeById(o.storeId); return s && s.areaKey === state.detailArea; });
  return list.slice().sort((a, b) => b.price - a.price);
}

function screenDetail() {
  const { kind, id } = state.detail;
  const item = findItem(kind, id);
  if (!item) return '<div class="empty">商品が見つかりませんでした…</div>';
  pushHist(kind, id);

  const isBox = kind === 'box';
  const isPsa = kind === 'psa';
  const m = marketOf(item);
  const sealed = isBox ? bestBuy(item, 'sealed') : bestBuy(item);
  const opened = isBox ? bestBuy(item, 'opened') : null;
  const best = sealed || bestBuy(item);
  const bestStore = best ? storeById(best.storeId) : null;
  const kw = searchKeyword(item, kind);

  const sumLeft = isPsa
    ? `<div class="sum-card">
      <div class="sum-head"><span class="lbl"><span class="dot"></span>グレード</span><span class="det">PSA</span></div>
      <div class="sum-kind">鑑定品</div>
      <div class="sum-big">PSA10</div>
      <div class="sum-note">${item.code ? `型番 ${esc(item.code)}` : '型番なし（画像の絵柄で判別）'}</div>
      ${item.set ? `<div class="sum-mini">${esc(item.set)}</div>` : ''}
    </div>`
    : `<div class="sum-card">
      <div class="sum-head"><span class="lbl"><span class="dot"></span>フリマ相場</span><span class="det">詳細${icon('chevron')}</span></div>
      <div class="sum-kind">${isBox ? '未開封BOX' : 'シングル'}</div>
      <div class="sum-big">${yen(m.m)}</div>
      <div class="sum-note">${m.m ? `手取り目安 ${yen(m.mNet)}・${md(item.marketMeta && item.marketMeta.mercariAsOf)}確認` : 'メルカリ相場は未設定'}</div>
      ${m.s ? `<div class="sum-mini">スニダン ${yen(m.s)}（${md(item.marketMeta && item.marketMeta.snkrdunkAsOf)}）</div>` : ''}
    </div>`;

  const sumRight = `<div class="sum-card">
      <div class="sum-head"><span class="lbl"><span class="dot"></span>${esc(bestStoreLabel(bestStore))}</span><span class="det">詳細${icon('chevron')}</span></div>
      <div class="sum-kind">${isBox ? (state.detailCond === 'opened' ? 'シュリンク無し' : '未開封BOX') : isPsa ? 'PSA10 買取' : '店頭買取'}</div>
      <div class="sum-big">${yen(best ? best.price : null)}</div>
      <div class="sum-note">${bestStore ? `${esc(bestStore.short)}・${storeCount(item)}店舗比較` : '買取価格は未登録'}</div>
      ${isBox && opened ? `<div class="sum-mini">シュリンク無し ${yen(opened.price)}（${esc((storeById(opened.storeId) || {}).short || '')}）</div>` : ''}
    </div>`;

  const segTabs = isPsa ? '' : `<div class="seg2">
      <button type="button" data-act="detail-tab" data-tab="buy" aria-selected="${state.detailTab === 'buy'}">買取価格</button>
      <button type="button" data-act="detail-tab" data-tab="sell" aria-selected="${state.detailTab === 'sell'}">${isBox ? 'シュリンク比較' : '販売価格・サヤ取り'}</button>
    </div>`;

  const offers = detailOffers(item, kind);
  const sellList = sellOffers(item).slice().sort((a, b) => a.price - b.price);

  const buyRows = offers.length
    ? offers.map((o, i) => {
      const s = storeById(o.storeId);
      if (!s) return '';
      const medal = i === 0 ? '🏆 1位' : i === 1 ? '2位' : i === 2 ? '3位' : '';
      const ribbon = medal ? `<span class="ribbon" style="${i === 1 ? 'background:linear-gradient(180deg,#e6e9ef,#c9ced9);color:#3c4350' : i === 2 ? 'background:linear-gradient(180deg,#f0d0b3,#d9a97e);color:#4a2c00' : ''}">${medal}</span>` : '';
      return `<div class="store-card${i === 0 ? ' top' : ''}${medal ? ' has-ribbon' : ''}">
        ${ribbon}
        <div class="store-top">
          ${avatar(s)}
          <div class="store-main">
            <div class="store-name">${esc(s.name)}${icon('verify', 'verify')}</div>
            <div class="store-line">${isBox ? (o.cond === 'opened' ? 'シュリンク無し' : '未開封BOX') : isPsa ? 'PSA10買取' : 'シングル買取'}・${esc(s.areaKey)}</div>
            <div class="store-tags">${(s.methods || []).map((mm) => `<span class="tag2 ${mm.indexOf('郵送') >= 0 ? '' : 'pink'}">${esc(mm)}</span>`).join('')}</div>
          </div>
          <div class="store-price"><div class="p">${yen(o.price)}</div><div class="t">${esc(ago(o.asOf))}${o.source === 'sample' ? '・サンプル' : ''}</div></div>
        </div>
        <div class="store-actions">
          <a class="mini x" href="https://x.com/${esc(s.x)}" target="_blank" rel="noopener noreferrer">X</a>
          <a class="mini" href="${esc(xBuyUrl(s.id))}" target="_blank" rel="noopener noreferrer">買取表</a>
          <a class="mini pink" href="${esc(mapUrl(s))}" target="_blank" rel="noopener noreferrer">${icon('map')}地図</a>
        </div>
      </div>`;
    }).join('')
    : `<div class="empty">条件に合うお店が見つかりませんでした…<br>フィルタを外してみてくださいね🌸${state.scope === 'aichi' ? `<br><br>愛知の店にはこの商品の買取がありません。<br>${scopeSwitchBtn('郵送・秋葉原の価格も見る')}` : ''}</div>`;

  const sellCards = sellList.map((o) => {
    const s = storeById(o.storeId);
    if (!s) return '';
    return `<div class="store-card">
      <div class="store-top">
        ${avatar(s)}
        <div class="store-main"><div class="store-name">${esc(s.name)}</div><div class="store-line">販売価格${o.cond ? '・状態' + esc(o.cond) : ''}</div></div>
        <div class="store-price"><div class="p">${yen(o.price)}</div><div class="t">${esc(ago(o.asOf))}</div></div>
      </div>
    </div>`;
  }).join('');

  const arb = arbOf(item);
  const arbCard = arb ? `<div class="store-card top">
      <div class="sum-head"><span class="lbl"><span class="dot"></span>サヤ取り</span></div>
      <div class="sum-big">+${yen(arb.diff)}</div>
      <div class="sum-note">${esc((storeById(arb.sell.storeId) || {}).short || '')} ${yen(arb.sell.price)} で仕入れ → ${esc((storeById(arb.buy.storeId) || {}).short || '')} ${yen(arb.buy.price)} で売却</div>
    </div>` : '';

  const boxCompare = `<div class="store-card">
      <div class="sum-head"><span class="lbl"><span class="dot"></span>シュリンク有無の比較</span></div>
      <div class="sum-mini" style="font-size:13.5px;line-height:2">
        未開封 ${yen(sealed ? sealed.price : null)}（${esc((storeById(sealed ? sealed.storeId : '') || {}).short || '—')}）<br>
        シュリンク無し ${yen(opened ? opened.price : null)}（${esc((storeById(opened ? opened.storeId : '') || {}).short || '—')}）
      </div>
      <p class="hint" style="padding:8px 0 0">ホムラはシュリンク有BOXが原則減額ゼロ対象。シュリ無は状態で減額されます。</p>
    </div>`;

  const sellBlock = isBox ? boxCompare : ((sellCards || arbCard) ? sellCards + arbCard : '<div class="empty">この商品の販売価格データはまだないんです〜</div>');

  const spread = buySpread(item, isBox ? state.detailCond : undefined);
  const spreadBanner = spread && spread.diff > 0 ? `<div class="gap-banner">
      <span class="gb-ico">📊</span>
      <span class="gb-main">
        <span class="gb-big">店舗差 最大${yen(spread.diff)}</span>
        <span class="gb-sub">最高 ${esc((storeById(spread.hi.storeId) || {}).short || '')} ${yen(spread.hi.price)} ↔ 最安 ${esc((storeById(spread.lo.storeId) || {}).short || '')} ${yen(spread.lo.price)}・${spread.stores}店で比較</span>
      </span>
    </div>` : '';

  const rows = isPsa ? buyRows : (state.detailTab === 'buy' ? buyRows : sellBlock);

  return `<div class="detail-wrap">
    <div class="detail-product">
      ${thumb(item, kind)}
      <div class="detail-info">
        <div class="detail-name">${esc(item.name)}</div>
        ${detailSub(item, isBox) ? `<div class="detail-dash">${esc(detailSub(item, isBox))}</div>` : ''}
        <div class="chip-row">
          ${isPsa ? '<span class="chip2 psa">PSA10</span>' : `<span class="chip2">${isBox ? 'BOX' : 'カード'}</span>`}
          ${item.rarity && !isPsa ? `<span class="chip2">${esc(item.rarity)}</span>` : ''}
          ${item.code && item.code !== '—' ? `<span class="chip2">${esc(item.code)}</span>` : ''}
        </div>
        <div class="fav-count">${storeCount(item)}店舗で買取${isPsa ? '・PSA10鑑定品' : `・${sellOffers(item).length}件の販売価格`}</div>
      </div>
    </div>
    <div class="actions3">
      <a class="act red" href="${mercariUrl(kw)}" target="_blank" rel="noopener noreferrer">${icon('tag')}メルカリ相場</a>
      <a class="act black" href="${snkrdunkUrl(kw)}" target="_blank" rel="noopener noreferrer">スニダン で検索</a>
      <button class="act pink" type="button" data-act="detail-quote">${icon('calc')}売るナビ</button>
    </div>
    <div class="summary2">${sumLeft}${sumRight}</div>
    ${spreadBanner}
    ${isPsa ? `<div class="gap-banner psa-note">
      <span class="gb-ico">💎</span>
      <span class="gb-main">
        <span class="gb-big">PSA10の買取価格です</span>
        <span class="gb-sub">ケース割れ・インクド・日焼け・旧ラベルは減額／返却の対象。状態と在庫で価格が変わります。</span>
      </span>
    </div>` : ''}
    ${segTabs}
    <div class="filter-row">
      <button class="fchip" type="button" data-act="detail-mail" aria-pressed="${state.detailMail}"><span class="box" style="${state.detailMail ? 'background:var(--pink-fill);border-color:var(--pink-fill);color:#fff' : ''}">${state.detailMail ? '✓' : ''}</span>郵送買取</button>
      <select id="areaSelect" class="fchip" aria-label="エリア" style="appearance:none;padding-right:26px;background-image:none">
        ${AREAS.map((a) => `<option value="${a === 'すべて' ? 'all' : a}" ${state.detailArea === (a === 'すべて' ? 'all' : a) ? 'selected' : ''}>エリア ${a}</option>`).join('')}
      </select>
      <a class="map-btn" href="${bestStore ? esc(mapUrl(bestStore)) : '#'}" target="_blank" rel="noopener noreferrer">${icon('map')}地図表示</a>
    </div>
    ${isBox ? `<div class="filter-row" style="border-top:.5px solid var(--line)">
      <button class="fchip" type="button" data-act="detail-cond" data-cond="sealed" aria-pressed="${state.detailCond === 'sealed'}">未開封</button>
      <button class="fchip" type="button" data-act="detail-cond" data-cond="opened" aria-pressed="${state.detailCond === 'opened'}">シュリンク無し</button>
    </div>` : ''}
    <div class="rank-list">${rows}</div>
    <p class="hint">${esc(state.data.meta.disclaimer)}</p>
  </div>`;
}

/* ---------------- sheet ---------------- */

function openSheet(html) {
  state.sheet = html;
  const wrap = document.getElementById('sheetWrap');
  document.getElementById('sheetBody').innerHTML = html;
  wrap.hidden = false;
}
function closeSheet() {
  state.sheet = null;
  document.getElementById('sheetWrap').hidden = true;
}

function gameSheetHtml() {
  return `<div class="sheet-handle"></div><div class="sheet-title">どのトレカを見ますか？</div>
    ${state.data.games.map((g) => `<button class="sheet-item" type="button" data-act="game-set" data-game="${esc(g.id)}" aria-selected="${state.game === g.id}">
      <span class="gp-ico">${GAME_ICON[g.id] || '🎴'}</span><span>${esc(g.label === 'ポケカ' ? 'ポケモンカード' : 'ワンピースカード')}</span>
      ${state.game === g.id ? `<span class="check">✓</span>` : ''}
    </button>`).join('')}`;
}

function histSheetHtml() {
  const keys = histNow();
  const rows = keys.map((k) => { const { kind, id } = parseKey(k); return { kind, item: findItem(kind, id) }; }).filter((x) => x.item);
  return `<div class="sheet-handle"></div><div class="sheet-title">最近見た商品🎴</div>
    ${rows.length ? rows.map(({ kind, item }) => {
      const b = kind === 'box' ? bestBuy(item, 'sealed') : bestBuy(item);
      return `<button class="history-item" type="button" data-act="detail" data-kind="${esc(kind)}" data-id="${esc(item.id)}">
        <span><span class="h-name">${esc(item.name)}</span><br><span class="h-date">${kind === 'box' ? 'BOX' : kind === 'psa' ? 'PSA10' : esc(item.rarity || 'カード')}</span></span>
        <span class="price">${yen(b ? b.price : null)}</span>
      </button>`;
    }).join('') : '<div class="empty">まだ履歴がありません〜</div>'}`;
}

/* ---------------- render ---------------- */

function render(scroll) {
  document.getElementById('appHeader').innerHTML = headerHtml();
  document.getElementById('tabbar').innerHTML = tabbarHtml();
  document.getElementById('ctaSlot').innerHTML = ctaHtml();
  document.body.classList.toggle('has-cta', state.tab === 'home' && !state.detail);
  const view = document.getElementById('view');
  if (state.detail) view.innerHTML = screenDetail();
  else if (state.page && state.page.type === 'store') view.innerHTML = screenStorePage();
  else if (state.page && state.page.type === 'set') view.innerHTML = screenSetPage();
  else if (state.page && state.page.type === 'guarantee') view.innerHTML = screenGuaranteePage();
  else if (state.tab === 'home') view.innerHTML = screenHome();
  else if (state.tab === 'search') view.innerHTML = screenSearch();
  else if (state.tab === 'favs') view.innerHTML = screenFavs();
  else if (state.tab === 'quote') view.innerHTML = screenQuote();
  else view.innerHTML = screenStores();
  if (scroll) { view.scrollTop = 0; if (window.scrollY) window.scrollTo(0, 0); }
}

function renderSearchResults() {
  const el = document.getElementById('searchResults');
  if (!el) { render(); return; }
  el.innerHTML = searchResultsHtml();
  const c = document.getElementById('countLine');
  if (c) c.textContent = resultCountText();
}

/* ---------------- toast ---------------- */

let toastTimer = null;
function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 1700);
}

/* ---------------- navigation ---------------- */

function goDetail(kind, id) {
  state.detail = { kind, id };
  state.detailTab = 'buy';
  state.detailMail = false;
  state.detailArea = 'all';
  state.detailCond = 'sealed';
  history.pushState({ detail: itemKey(kind, id) }, '');
  render(true);
}

function openPage(page) {
  state.page = page;
  state.band = 'all';
  state.detail = null;
  history.pushState({ page: page.type }, '');
  render(true);
}

function goBack() {
  if (history.state && (history.state.detail || history.state.page)) { history.back(); return; }
  state.detail = null;
  state.page = null;
  render(true);
}

window.addEventListener('popstate', () => {
  if (state.detail) { state.detail = null; render(true); }
  else if (state.page) { state.page = null; render(true); }
});

/* ---------------- events ---------------- */

function idxOf(el) {
  const row = el.closest('[data-idx]');
  return row ? Number(row.getAttribute('data-idx')) : -1;
}

document.addEventListener('click', (e) => {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const act = el.getAttribute('data-act');

  switch (act) {
    case 'tab': {
      state.tab = el.getAttribute('data-tab');
      state.detail = null;
      state.page = null;
      state.open.clear();
      if (e.target.closest('.sheet')) closeSheet();
      render(true);
      return;
    }
    case 'scope': {
      state.scope = el.getAttribute('data-scope') === 'all' ? 'all' : 'aichi';
      save(LS.scope, state.scope);
      render(true);
      return;
    }
    case 'shortcut': {
      const mode = el.getAttribute('data-mode');
      if (mode) {
        state.mode = mode; state.tab = 'search'; state.query = ''; state.setFilter = 'all'; state.detail = null; state.page = null;
        const pb = el.getAttribute('data-psa-band'); if (pb) state.psaBand = pb;
        const ps = el.getAttribute('data-psa-sort'); if (ps) state.psaSort = ps;
      }
      render(true);
      return;
    }
    case 'store': {
      const sid = el.getAttribute('data-id');
      const st = storeById(sid);
      if (st && state.scope === 'aichi' && st.scope === 'national') {
        state.scope = 'all';
        save(LS.scope, state.scope);
        toast('🗾 全国の店舗表示に切り替えました');
      }
      state.storeKind = defaultStoreKind(sid);
      openPage({ type: 'store', id: sid });
      return;
    }
    case 'set-page': {
      const key = el.getAttribute('data-key');
      const ls = latestSets().find((x) => String(x.code || x.boxId) === String(key));
      if (ls) openPage({ type: 'set', label: ls.label, code: ls.code, set: ls.set, boxId: ls.boxId, release: ls.release });
      return;
    }
    case 'guarantee-page': openPage({ type: 'guarantee' }); return;
    case 'store-kind': state.storeKind = el.getAttribute('data-kind'); render(); return;
    case 'band': state.band = el.getAttribute('data-band') || 'all'; render(); return;
    case 'psa-band': state.psaBand = el.getAttribute('data-band') || 'all'; render(); return;
    case 'psa-sort': state.psaSort = el.getAttribute('data-sort') || 'price'; render(); return;
    case 'game-sheet': openSheet(gameSheetHtml()); return;
    case 'game-set': {
      const g = el.getAttribute('data-game');
      if (g !== state.game) {
        state.game = g;
        state.query = '';
        state.setFilter = 'all';
        state.detail = null;
        state.mode = 'card';
        state.page = null;
        state.band = 'all';
        state.psaBand = 'u3';
        state.psaSort = 'price';
        state.storeKind = 'card';
        try { localStorage.setItem(LS.game, g); } catch (err) { /* noop */ }
      }
      closeSheet();
      render(true);
      return;
    }
    case 'sheet-close': closeSheet(); return;
    case 'hist-sheet': openSheet(histSheetHtml()); return;
    case 'cta-quote': state.tab = 'quote'; state.detail = null; render(true); return;
    case 'detail': goDetail(el.getAttribute('data-kind'), el.getAttribute('data-id')); if (state.sheet) closeSheet(); return;
    case 'back': goBack(); return;
    case 'fav': {
      const kind = el.getAttribute('data-kind');
      const id = el.getAttribute('data-id');
      const arr = favsNow();
      const key = itemKey(kind, id);
      const i = arr.indexOf(key);
      if (i >= 0) { arr.splice(i, 1); toast('お気に入りから外しました〜'); }
      else { arr.push(key); toast('お気に入りに保存しました♡'); }
      save(LS.favs, state.favs);
      render();
      return;
    }
    case 'detail-tab': state.detailTab = el.getAttribute('data-tab'); render(); return;
    case 'detail-mail': state.detailMail = !state.detailMail; render(); return;
    case 'detail-cond': state.detailCond = el.getAttribute('data-cond'); render(); return;
    case 'detail-quote': {
      const { kind, id } = state.detail;
      const list = holdingsNow();
      const cond = kind === 'box' ? 'sealed' : '';
      const found = list.find((h) => h.kind === kind && h.id === id && h.cond === cond);
      if (found) found.qty = Math.min(99, found.qty + 1);
      else list.push({ kind, id, qty: 1, cond });
      save(LS.holdings, state.holdings);
      state.detail = null;
      state.tab = 'quote';
      render(true);
      toast('見積もりに追加しました✨');
      return;
    }
    case 'mode': state.mode = el.getAttribute('data-mode'); render(true); return;
    case 'set-filter': state.setFilter = el.getAttribute('data-set'); render(); return;
    case 'min-diff': state.minDiff = Number(el.getAttribute('data-v')) || 0; render(); return;
    case 'box-cond': state.boxCond = el.getAttribute('data-cond'); render(); return;
    case 'clear-query': state.query = ''; render(); {
      const q = document.getElementById('query'); if (q) q.focus();
    } return;
    case 'qty-plus': case 'qty-minus': {
      const i = idxOf(el);
      const list = holdingsNow();
      if (!list[i]) return;
      list[i].qty += act === 'qty-plus' ? 1 : -1;
      if (list[i].qty < 1) list.splice(i, 1);
      save(LS.holdings, state.holdings);
      render();
      return;
    }
    case 'qty-del': {
      const i = idxOf(el);
      const list = holdingsNow();
      if (!list[i]) return;
      list.splice(i, 1);
      save(LS.holdings, state.holdings);
      render();
      return;
    }
    case 'hold-cond': {
      const i = idxOf(el);
      const list = holdingsNow();
      if (!list[i]) return;
      list[i].cond = list[i].cond === 'opened' ? 'sealed' : 'opened';
      save(LS.holdings, state.holdings);
      render();
      return;
    }
    case 'hold-add': {
      const sel = document.getElementById('addSelect');
      if (!sel || !sel.value) return;
      const [kind, id] = sel.value.split(':');
      const list = holdingsNow();
      const cond = kind === 'box' ? 'sealed' : '';
      const found = list.find((h) => h.kind === kind && h.id === id && h.cond === cond);
      if (found) found.qty = Math.min(99, found.qty + 1);
      else list.push({ kind, id, qty: 1, cond });
      save(LS.holdings, state.holdings);
      render();
      toast('手持ちに追加しました🌸');
      return;
    }
    case 'hold-sample': {
      state.holdings[state.game] = clone((state.data.demoHoldings || {})[state.game] || []);
      save(LS.holdings, state.holdings);
      render();
      toast('サンプルを入れてみました〜');
      return;
    }
    case 'hold-clear': {
      state.holdings[state.game] = [];
      save(LS.holdings, state.holdings);
      render();
      toast('手持ちを空にしました');
      return;
    }
    case 'hold-reset': {
      state.holdings[state.game] = clone((state.data.demoHoldings || {})[state.game] || []);
      save(LS.holdings, state.holdings);
      render();
      toast('手持ちを初期化しました🌸');
      return;
    }
    default: return;
  }
});

document.addEventListener('change', (e) => {
  if (e.target && e.target.id === 'areaSelect') {
    state.detailArea = e.target.value;
    render();
  }
});

document.addEventListener('input', (e) => {
  if (e.target && e.target.id === 'query') {
    state.query = e.target.value;
    renderSearchResults();
  }
});

/* ---------------- boot ---------------- */

const APP_VERSION = '0.9.8';

async function init() {
  try {
    const res = await fetch('data.json?t=' + Date.now(), { cache: 'no-store' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    state.data = await res.json();
    const latest = state.data && state.data.meta && state.data.meta.version;
    if (latest && latest !== APP_VERSION && !location.search.includes('v=' + latest)) {
      location.replace(location.pathname + '?v=' + encodeURIComponent(latest));
      return;
    }
  } catch (err) {
    document.getElementById('view').innerHTML = `<div class="empty" style="margin-top:20px">あれっ、データ（data.json）を読み込めませんでした…<br><br>ローカルで見るときは、このフォルダで<br><b>python3 -m http.server</b><br>を実行してから開いてくださいね。<br><br><small>${esc(err.message)}</small></div>`;
    return;
  }
  loadPrefs();
  render();
}

init();
