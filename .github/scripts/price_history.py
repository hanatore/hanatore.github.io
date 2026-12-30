#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CARD MARKET 価格履歴シード（price-history-seed.js）の増分マージ。

prices-latest.js（現在の巡回スナップショット）に含まれる「観測日 observed」が
シードの最終日より新しい行だけを取り出し、product × state × shop × 観測日 の
最高価格として履歴へ追記する。

ルール（元の build_price_history_seed.py と同じ除外条件）:
  - state は confirmed / stale のみ
  - 価格は正の整数（50,000,000 円以下）
  - officialSource に amtaf を含む行は除外（誤データ既知）
  - condition が「ペリペリなし」「統一パック」等の特殊行（state 'x'）は除外
  - ボックスは condition から シュリンク有='w' / シュリンク無='o' / 不明='u'、
    それ以外は 's' に分類

サイズ対策（変更点＋最新観測アンカー方式）:
  - 同じ key（product×shop×state）で価格が変わった日は「変更点」として残す
  - 価格が変わらない日の観測は「最新観測アンカー」を1行だけ最新日に移動する
  - 新規に現れた key は最初の観測をそのまま残す
  → 値動きのない毎日の再掲でシードが肥大化しない。グラフの最終点は常に最新観測日になる。
"""
from __future__ import annotations

import json
import re

SEED_PREFIX = "window.CM_PRICE_HISTORY="
PL_PREFIX = "window.CM_PRICES_LATEST="

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

AREA_CODE = {"": 0, "愛知": 1, "大阪": 2, "東京": 3}
LOCAL_RE = re.compile(r"愛知|名古屋|大須|豊橋|岡崎|豊田|一宮|金山|天白|万松寺|上前津")
OSAKA_RE = re.compile(r"大阪|なんば|難波")
TOKYO_RE = re.compile(r"東京|秋葉原|八王子|池袋|新宿")

SHRINK_W = re.compile(r"シュリンク\s*(有|付|あり|付き|有り)|シュリ有|テープ\s*(付き?|あり|有(?!無))|テープ付き")
SHRINK_WO = re.compile(r"シュリンク\s*(無|なし|無し)|シュリ無|テープ\s*カット|テープ\s*(なし|無し?)|ペリペリなし|ペリペリ無")
ODD_TOKENS = ("touitsu_pack", "periperi_none")


def parse_js(text: str, prefix: str):
    if not text.startswith(prefix):
        raise ValueError(f"prefix mismatch: expected {prefix!r}, got {text[:40]!r}")
    body = text[len(prefix):].strip()
    if body.endswith(";"):
        body = body[:-1].strip()
    return json.loads(body)


def norm_name(s: str) -> str:
    s = (s or "").replace("🐣", "").replace("★", "").strip()
    return re.sub(r"\s+", " ", s)


def shop_key(name: str) -> str:
    """店舗名の表記ゆれを同一キーへ寄せる（元ビルダーと同じ規則）。"""
    n = norm_name(name).replace(" ", "").replace("　", "")
    if not n:
        return ""

    def has(*ws):
        return any(w in n for w in ws)

    if has("EXPO", "エキスポ"):
        return "expo"
    if has("ホムラ"):
        if has("名古屋"):
            return "homura_nagoya"
        if has("なんば", "難波"):
            return "homura_namba"
        return "homura_honten"
    if has("ひよこ"):
        return "hiyoko"
    if has("ラントゥ", "Runto", "RUNTO"):
        return "runto"
    if has("シンソク"):
        return "shinsoku"
    if has("サムライ"):
        return "samurai"
    if has("海峡通信"):
        return "kaikyo"
    if has("AMTAF", "アムタフ"):
        if has("名古屋"):
            return "amtaf_nagoya"
        if has("大阪", "日本橋"):
            return "amtaf_osaka"
        return "amtaf_other"
    if has("KoDuckYa", "コダック"):
        if has("岡崎"):
            return "koduckya_okazaki"
        if has("大須"):
            return "koduckya_osu"
        return "koduckya_other"
    if has("らいおん"):
        return "raion"
    if has("番長"):
        return "bancho"
    if has("おたちゅう"):
        if has("5号店"):
            return "otachu5"
        if has("2号店"):
            return "otachu2"
        return "otachu_other"
    if has("トレカバンク"):
        return "torecabank"
    if has("ネクストジェン"):
        return "nextgen"
    if has("ネクストプロ"):
        return "nextpro"
    if has("ルデヤ"):
        return "rudeya"
    if has("GIRAFULL", "ジラフル"):
        return "girafull"
    if has("晴れる屋2", "晴レルヤ2", "ハレツー"):
        return "hareruya2"
    if has("トレカキャンプ"):
        return "torecamp"
    if has("もえたく"):
        return "moetaku"
    if has("WonderLiz"):
        return "wonderliz"
    if has("トレカマサイ"):
        return "torecamasai"
    if has("プレイズ"):
        return "pleiades"
    if has("三洋堂"):
        return "sanyodo"
    if has("トレカライン"):
        return "torecaline"
    if has("カードラボ"):
        return "cardlabo"
    if has("フルアヘッド"):
        return "fullahead"
    if has("カードラッシュ"):
        return "cardrush"
    if has("PRICEBASE"):
        return "pricebase"
    if has("ローリエ"):
        return "laurier"
    if has("トレカプロ"):
        return "torecapro"
    if has("トレカリミテッド"):
        return "torecalimited"
    if has("トレカマスター"):
        return "torecamaster"
    k = re.sub(r"\([^()]*\)", "", n)
    k = re.sub(r"（[^（）]*）", "", k)
    return k


def area_of(name: str, region: str) -> str:
    name = name or ""
    region = region or ""
    if re.search(r"全国.拠点", region):
        return ""
    t = name + " " + region
    if re.search(r"公式共通|支店未確認", name) and not LOCAL_RE.search(region):
        return ""
    keys = [k for k, rx in (("愛知", LOCAL_RE), ("大阪", OSAKA_RE), ("東京", TOKYO_RE)) if rx.search(t)]
    return keys[0] if len(keys) == 1 else ""


def state_of(ptype: str, cond: str, name: str = "") -> str:
    c = cond or ""
    if ptype == "box":
        raw = c + " " + (name or "")
        if any(t in c for t in ODD_TOKENS) or "統一パック" in c or "ペリペリなし" in c:
            return "x"
        if not c:
            w = bool(SHRINK_W.search(raw))
            wo = bool(SHRINK_WO.search(raw))
        else:
            w = bool(SHRINK_W.search(c))
            wo = bool(SHRINK_WO.search(c))
        if w and not wo:
            return "w"
        if wo and not w:
            return "o"
        if w and wo:
            return "x"
        return "u"
    return "s"


def merge_history(seed_text: str, pl_text: str, alive_keys=None, alive_shops=None) -> tuple[str | None, dict]:
    """seed_text に pl_text の新規観測日をマージした新しいシード文字列を返す。

    alive_keys / alive_shops を渡した場合（過去スナップショットの取り込み時のみ）:
      「今も prices-latest に残っている店舗なのに、その商品×状態の行が最新スナップショットに無い」
      観測は、後から誤データとして削除・付け替えされた行とみなして取り込まない。
      （店舗ごと巡回対象から消えた場合は正当な履歴なので残す）
    変更がなければ (None, stats) を返す。
    """
    seed = parse_js(seed_text, SEED_PREFIX)
    pl = parse_js(pl_text, PL_PREFIX)

    dates: list[str] = seed.get("dates") or []
    products: list[str] = seed.get("products") or []
    shops: list[str] = seed.get("shops") or []
    areas: list[int] = seed.get("areas") or []
    alias: dict = seed.get("alias") or {}
    rows: list = seed.get("rows") or []

    stats = {
        "old_last_date": dates[-1] if dates else "",
        "old_rows": len(rows),
        "new_rows_added": 0,
        "new_dates": [],
        "new_products": 0,
        "new_shops": 0,
    }
    last_date = dates[-1] if dates else ""

    pidx = {p: i for i, p in enumerate(products)}
    didx = {d: i for i, d in enumerate(dates)}

    # 既存の店舗表示名から shop_key → index を引けるようにする
    key_to_idx: dict[str, int] = {}
    for i, nm in enumerate(shops):
        k = shop_key(nm)
        if k and k not in key_to_idx:
            key_to_idx[k] = i

    # key=(pidx, shopidx, state) ごとの最新の記録（day, price）
    # 行は [pidx, didx, shopidx, state, price] または [..., 1]（1=最新観測アンカー行）
    latest: dict[tuple[int, int, str], tuple[str, int]] = {}
    anchor_idx: dict[tuple[int, int, str], int] = {}
    for i, r in enumerate(rows):
        k = (r[0], r[2], r[3])
        d = dates[r[1]]
        cur = latest.get(k)
        if cur is None or d > cur[0]:
            latest[k] = (d, r[4])
        if len(r) > 5 and r[5] == 1:
            anchor_idx[k] = i

    # --- prices-latest から新規観測日だけ収集 ---
    obs: dict[tuple[str, int, int, str], int] = {}
    skipped = {"old": 0, "state": 0, "bad_price": 0, "amtaf": 0, "odd_cond": 0, "no_date": 0, "no_shop": 0, "removed_later": 0}
    for r in pl.get("prices") or []:
        if not isinstance(r, dict):
            continue
        day = str(r.get("observed") or "")[:10]
        if not DATE_RE.match(day):
            skipped["no_date"] += 1
            continue
        if day <= last_date:
            skipped["old"] += 1
            continue
        st_raw = r.get("state")
        if st_raw not in ("confirmed", "stale"):
            skipped["state"] += 1
            continue
        try:
            price = int(r.get("price"))
        except Exception:
            skipped["bad_price"] += 1
            continue
        if price <= 0 or price > 50_000_000:
            skipped["bad_price"] += 1
            continue
        off = r.get("officialSource")
        if off and "amtaf" in str(off).lower():
            skipped["amtaf"] += 1
            continue
        product = r.get("product")
        shop = (r.get("shop") or "").strip()
        if not product or not shop:
            skipped["no_shop"] += 1
            continue
        ptype = r.get("type") or ""
        state = state_of(ptype, r.get("condition") or "", r.get("name") or "")
        if state == "x":
            skipped["odd_cond"] += 1
            continue
        if alive_keys is not None and shop in (alive_shops or ()) and (product, shop, state) not in alive_keys:
            skipped["removed_later"] += 1
            continue

        pi = pidx.get(product)
        if pi is None:
            pi = len(products)
            products.append(product)
            pidx[product] = pi
            stats["new_products"] += 1

        if shop in alias:
            si = alias[shop]
        else:
            sk = shop_key(shop)
            if sk in key_to_idx:
                si = key_to_idx[sk]
            else:
                si = len(shops)
                shops.append(shop)
                areas.append(AREA_CODE.get(area_of(shop, r.get("region") or ""), 0))
                key_to_idx[sk] = si
                stats["new_shops"] += 1
            alias[shop] = si

        ok = (day, pi, si, state)
        prev = obs.get(ok)
        if prev is None or price > prev:
            obs[ok] = price

    stats["observations_new_day"] = len(obs)
    if not obs:
        stats["skipped"] = skipped
        return None, stats

    # 新しい日付を昇順で末尾に追加（すべて last_date より後）
    new_days = sorted({k[0] for k in obs})
    for d in new_days:
        didx[d] = len(dates)
        dates.append(d)
    stats["new_dates"] = new_days

    added = 0
    moved = 0
    for day in new_days:
        di = didx[day]
        day_items = [(k, p) for k, p in obs.items() if k[0] == day]
        day_items.sort(key=lambda x: (x[0][1], x[0][2], x[0][3]))
        for (_, pi, si, state), price in day_items:
            k = (pi, si, state)
            cur = latest.get(k)
            if cur is not None and price == cur[1]:
                # 同値の観測 → 最新観測アンカー行を今日へ動かす（無ければ新規追加）
                ai = anchor_idx.get(k)
                if ai is not None:
                    rows[ai][1] = di
                    rows[ai][4] = price
                    moved += 1
                else:
                    rows.append([pi, di, si, state, price, 1])
                    anchor_idx[k] = len(rows) - 1
                    added += 1
                latest[k] = (day, price)
            else:
                # 初観測 or 値変わり → 新しい観測点を追加。旧アンカーは恒久点に格下げ
                ai = anchor_idx.pop(k, None)
                if ai is not None:
                    if len(rows[ai]) > 5:
                        rows[ai] = rows[ai][:5]
                rows.append([pi, di, si, state, price, 1])
                anchor_idx[k] = len(rows) - 1
                latest[k] = (day, price)
                added += 1

    seed["dates"] = dates
    seed["products"] = products
    seed["shops"] = shops
    seed["areas"] = areas
    seed["alias"] = alias
    seed["rows"] = rows
    seed["generatedAt"] = __import__("datetime").datetime.now(
        __import__("datetime").timezone(__import__("datetime").timedelta(hours=9))
    ).isoformat(timespec="seconds")

    stats["new_rows_added"] = added
    stats["anchors_moved"] = moved
    stats["new_rows_total"] = len(seed["rows"])
    stats["skipped"] = skipped
    out = SEED_PREFIX + json.dumps(seed, ensure_ascii=False, separators=(",", ":")) + ";\n"
    return out, stats
