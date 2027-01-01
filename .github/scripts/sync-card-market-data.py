#!/usr/bin/env python3
"""CARD MARKET 公開版 巡回データ自動同期 (hanatore/hanatore.github.io)

個人版リポジトリ hirokiminamiguchi0314-design/toreca-navi-nagoya の main ブランチ
card-market/ にある巡回データ3本を、認証なしで raw.githubusercontent.com から取得し、
安全ガードを通してから公開版の同じパスへ commit & push する。

- 追加トークン・Secrets 不要（GitHub Actions 組み込みの GITHUB_TOKEN を使用）
- 同期対象は DATA_FILES の3本だけ。lock.js などには一切触らない
- 同期後、prices-latest.js の新しい観測日（observed）を価格履歴シード
  card-market/price-history-seed.js へ増分マージする（グラフ専用・現在価格の集計には不参与）
  → グラフが「最終12/24」で止まらず、毎日の巡回で自動的に最新日まで伸びる
- 変更がなければ commit/push しない（Pages ビルドを無駄に起動しない）
- 1ファイルだけ検証失敗しても、他の正常なファイル（prices-latest.js / reservation-feed.js /
  price-history-seed.js）は同期を続行する。失敗したファイルはスキップしてログ・summaryに明記し、
  同期後に exit 1（部分成功＝要確認）で異常も見逃さない
- push 後に GitHub Pages ビルドが自動で起動しなかった場合は Pages API で正規にビルドを要求する
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from price_history import merge_history  # noqa: E402  (価格履歴シードの増分マージ)

REPO = os.environ.get("GITHUB_REPOSITORY", "hanatore/hanatore.github.io")
TOKEN = os.environ.get("SYNC_GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
API = "https://api.github.com"
SRC_BASE = (
    "https://raw.githubusercontent.com/hirokiminamiguchi0314-design/"
    "toreca-navi-nagoya/main/card-market"
)
DST_DIR = Path("card-market")
JST = timezone(timedelta(hours=9))
USER_AGENT = "hanatore-card-market-sync/1.0"
DRY_RUN = (os.environ.get("INPUT_DRY_RUN") or "0").strip().lower() in ("1", "true", "yes", "on")

# 同期対象はこの3本のみ（追加・変更しない）
DATA_FILES = {
    "prices-latest.js": {"prefix": "window.CM_PRICES_LATEST=", "kind": "object", "min_bytes": 1024},
    "reservation-feed.js": {"prefix": "window.cmReservationFeed=", "kind": "array", "min_bytes": 1024},
    "sale-latest.js": {"prefix": "window.CM_SALE_OFFERS=", "kind": "array", "min_bytes": 1024},
}

# 縮小・膨張の異常判定（直前の公開版と比べる）
MIN_SHRINK_RATIO = 0.5      # 50%未満に縮んだら異常
MAX_GROWTH_RATIO = 2.5      # 250%超に膨らんだら異常

# 価格履歴シード（グラフ専用）。prices-latest.js の新規観測日をここへ増分マージする
HISTORY_FILE = "price-history-seed.js"
HISTORY_PREFIX = "window.CM_PRICE_HISTORY="
HISTORY_MIN_SHRINK_RATIO = 0.95  # 履歴は減らない前提（わずかな変動のみ許容）
HISTORY_MAX_GROWTH_RATIO = 3.0   # 1回の同期で3倍を超えたら異常

# 個人情報・秘密情報の混入ガード（この3本は実データなので、実用上誤検出しない形にする）
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
EMAIL_ALLOWED_DOMAINS = {"example.com", "example.org", "example.net", "test.com"}
# ※このファイルは公開リポジトリに置くため、個人名そのものはここに書かず、
#   正規表現をUnicodeエスケープ（\uXXXX）・文字クラスで持つ。
PII_PATTERNS = [
    ("CARD MARKETの本人キー #k=", re.compile(r"#k=|#k%3D", re.IGNORECASE)),
    ("氏名(姓)", re.compile("\\u5357\\u53e3")),
    ("氏名(名)", re.compile("\\u5f18\\u6a39")),
    ("GitHubユーザー名", re.compile(r"hirokiminamiguchi|minamiguchi", re.IGNORECASE)),
    ("Xハンドル", re.compile(r"nan[k]ouhong[s]hu", re.IGNORECASE)),
    ("個人リポジトリ名", re.compile(r"toreca-navi-nagoya", re.IGNORECASE)),
    ("携帯電話番号", re.compile(r"(?<![0-9A-Za-z_])0[5789]0[-\s]?\d{4}[-\s]?\d{4}(?![0-9A-Za-z_])")),
    ("国際電話番号(+81)", re.compile(r"(?<![0-9A-Za-z_+])(?:＋|\+)\s?81[-\s]?\d{1,4}[-\s]?\d{2,4}[-\s]?\d{3,4}(?![0-9A-Za-z_])")),
    ("アクセストークン(GitHub)", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}")),
    ("APIキーらしき文字列", re.compile(r"sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("秘密鍵", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Bearerトークン", re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}")),
]


class ValidationError(Exception):
    pass


def log(msg: str) -> None:
    print(msg, flush=True)


def write_summary(md: str) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        try:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(md + "\n")
        except OSError:
            pass


def http_get(url: str, timeout: int = 120, attempts: int = 3) -> bytes:
    last = None
    for i in range(1, attempts + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache", "Pragma": "no-cache"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    raise ValidationError(f"HTTP {resp.status} for {url}")
                return resp.read()
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            last = err
            log(f"fetch attempt {i} failed for {url}: {err}")
            if i < attempts:
                time.sleep(3 * i)
    raise ValidationError(f"取得に失敗: {url} ({last})")


def api(method: str, path: str, body: dict | None = None, timeout: int = 60):
    if not TOKEN:
        raise ValidationError("SYNC_GH_TOKEN がありません（pages/builds API と push 確認に必要）")
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        API + path,
        method=method,
        data=data,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")[:500]
        return err.code, {"message": f"HTTP {err.code} {err.reason}: {detail}"}


def scan_pii(text: str) -> list[str]:
    hits: list[str] = []
    for m in EMAIL_RE.finditer(text):
        addr = m.group(0)
        domain = addr.rsplit("@", 1)[-1].lower()
        if domain in EMAIL_ALLOWED_DOMAINS:
            continue
        hits.append(f"メールアドレス: {addr[:80]}")
        if len(hits) >= 5:
            return hits
    for label, rx in PII_PATTERNS:
        m = rx.search(text)
        if m:
            s = max(0, m.start() - 20)
            e = min(len(text), m.end() + 20)
            hits.append(f"{label}: …{text[s:e]}…")
            if len(hits) >= 8:
                break
    return hits


def validate(name: str, data: bytes, current: bytes) -> dict:
    """取得データを検証し、要点の dict を返す。異常なら ValidationError。"""
    spec = DATA_FILES[name]
    size = len(data)
    if size < spec["min_bytes"]:
        raise ValidationError(f"{name}: サイズが異常に小さい ({size} bytes)")
    head = data[:512].lstrip()
    if head.startswith(b"<"):
        raise ValidationError(f"{name}: HTML応答の可能性 (先頭が '<')")
    if current:
        ratio = size / len(current)
        if ratio < MIN_SHRINK_RATIO:
            raise ValidationError(
                f"{name}: 極端な縮小 ({len(current)} -> {size} bytes, {ratio:.0%})"
            )
        if ratio > MAX_GROWTH_RATIO:
            raise ValidationError(
                f"{name}: 極端な膨張 ({len(current)} -> {size} bytes, {ratio:.0%})"
            )
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as err:
        raise ValidationError(f"{name}: UTF-8として読めない ({err})") from err

    if not text.startswith(spec["prefix"]):
        raise ValidationError(f"{name}: 先頭が {spec['prefix']} でない")
    body = text[len(spec["prefix"]):].strip()
    if not body.endswith(";"):
        raise ValidationError(f"{name}: 末尾が ';' でない")
    body = body[:-1].strip()
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as err:
        raise ValidationError(f"{name}: JSON構文エラー ({err})") from err

    meta: dict = {"size": size}
    if spec["kind"] == "object":
        if not isinstance(parsed, dict):
            raise ValidationError(f"{name}: オブジェクトではない")
        prices = parsed.get("prices")
        if not isinstance(prices, list) or not prices:
            raise ValidationError(f"{name}: prices が空、または配列でない")
        if not isinstance(parsed.get("generatedAt"), str):
            raise ValidationError(f"{name}: generatedAt がない")
        if any(not isinstance(x, dict) for x in prices[:50]):
            raise ValidationError(f"{name}: prices の要素がオブジェクトでない")
        meta["generatedAt"] = parsed.get("generatedAt")
        meta["prices_rows"] = len(prices)
        meta["asOf"] = parsed.get("asOf")
    else:
        if not isinstance(parsed, list):
            raise ValidationError(f"{name}: 配列ではない")
        if not parsed:
            raise ValidationError(f"{name}: 配列が空")
        if any(not isinstance(x, dict) for x in parsed[:50]):
            raise ValidationError(f"{name}: 要素がオブジェクトでない")
        meta["rows"] = len(parsed)
        times = [x.get("observed") or x.get("checkedAt") for x in parsed if isinstance(x, dict)]
        times = sorted(t for t in times if isinstance(t, str))
        if times:
            meta["latest"] = times[-1]

    pii = scan_pii(text)
    if pii:
        raise ValidationError(f"{name}: 個人情報・秘密情報らしき文字列を検出: " + " / ".join(pii))
    return meta


def validate_history(data: bytes, current: bytes) -> dict:
    """価格履歴シードの検証。異常なら ValidationError。"""
    size = len(data)
    if size < 1024:
        raise ValidationError(f"{HISTORY_FILE}: サイズが異常に小さい ({size} bytes)")
    if current:
        ratio = size / len(current)
        if ratio < HISTORY_MIN_SHRINK_RATIO:
            raise ValidationError(f"{HISTORY_FILE}: 履歴が縮んだ ({len(current)} -> {size} bytes, {ratio:.0%})")
        if ratio > HISTORY_MAX_GROWTH_RATIO:
            raise ValidationError(f"{HISTORY_FILE}: 極端な膨張 ({len(current)} -> {size} bytes, {ratio:.0%})")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as err:
        raise ValidationError(f"{HISTORY_FILE}: UTF-8として読めない ({err})") from err
    if not text.startswith(HISTORY_PREFIX):
        raise ValidationError(f"{HISTORY_FILE}: 先頭が {HISTORY_PREFIX} でない")
    body = text[len(HISTORY_PREFIX):].strip()
    if body.endswith(";"):
        body = body[:-1].strip()
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as err:
        raise ValidationError(f"{HISTORY_FILE}: JSON構文エラー ({err})") from err
    dates = parsed.get("dates")
    rows = parsed.get("rows")
    if not isinstance(dates, list) or not dates or dates != sorted(dates):
        raise ValidationError(f"{HISTORY_FILE}: dates が空、または昇順でない")
    if not isinstance(rows, list) or len(rows) < 100:
        raise ValidationError(f"{HISTORY_FILE}: rows が空、または少なすぎる")
    if any(not isinstance(r, list) or len(r) < 5 for r in rows[:200]):
        raise ValidationError(f"{HISTORY_FILE}: rows の要素形式が不正")
    pii = scan_pii(text)
    if pii:
        raise ValidationError(f"{HISTORY_FILE}: 個人情報・秘密情報らしき文字列を検出: " + " / ".join(pii))
    return {"size": size, "dates": len(dates), "rows": len(rows), "latest": dates[-1]}


def merge_and_validate_history(seed_bytes: bytes, pl_bytes: bytes) -> tuple[bytes, dict] | None:
    """既存シードに prices-latest の新規観測日をマージ。変化がなければ None。"""
    new_text, stats = merge_history(seed_bytes.decode("utf-8"), pl_bytes.decode("utf-8"))
    if new_text is None:
        return None
    new_bytes = new_text.encode("utf-8")
    meta = validate_history(new_bytes, seed_bytes)
    meta.update({
        "rows_added": stats["new_rows_added"],
        "anchors_moved": stats.get("anchors_moved", 0),
        "new_dates": stats["new_dates"],
        "rows_total": stats["new_rows_total"],
    })
    return new_bytes, meta


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(["git", *args], text=True, capture_output=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p


def commit_and_push(changed: dict[str, bytes], message: str) -> tuple[str, bool]:
    """3本を書き込んで commit & push。戻り値: (main の先端SHA, 新規commitを作ったか)"""
    files = list(changed.keys())
    for attempt in range(1, 4):
        for name, data in changed.items():
            (DST_DIR / name).write_bytes(data)
        git("add", "--", *[f"card-market/{f}" for f in files])
        st = git("status", "--porcelain", "--", *[f"card-market/{f}" for f in files]).stdout.strip()
        if st:
            git("commit", "-m", message, "--", *[f"card-market/{f}" for f in files])
        else:
            # 並行実行で既に同じ内容が入っていた
            log("作業ツリーに差分なし（並行同期で既に反映済み）")
            return git("rev-parse", "HEAD").stdout.strip(), False
        head = git("rev-parse", "HEAD").stdout.strip()
        push = git("push", "origin", "HEAD:main", check=False)
        if push.returncode == 0:
            return head, True
        log(f"push attempt {attempt} failed: {push.stderr.strip()[:500]}")
        if attempt == 3:
            raise RuntimeError("git push が3回とも失敗しました")
        time.sleep(5)
        git("fetch", "--depth=1", "origin", "main")
        git("reset", "--hard", "FETCH_HEAD")
    raise RuntimeError("unreachable")


def find_build(sha: str):
    code, builds = api("GET", f"/repos/{REPO}/pages/builds?per_page=30")
    if code != 200 or not isinstance(builds, list):
        log(f"pages builds 取得に失敗: {code} {builds}")
        return None
    for b in builds:
        if isinstance(b, dict) and b.get("commit") == sha:
            return b
    return None


def ensure_pages_build(sha: str) -> None:
    """push 後に Pages ビルドが起動しているか確認し、無ければ Pages API で正規に要求する。"""
    deadline = time.time() + 75
    build = None
    while time.time() < deadline:
        build = find_build(sha)
        if build:
            log(f"Pages build 自動起動を確認: status={build.get('status')} created={build.get('created_at')}")
            break
        time.sleep(5)
    if not build:
        log("Pages build の自動起動なし → Pages API でビルドを要求します")
        code, resp = api("POST", f"/repos/{REPO}/pages/builds")
        if code not in (200, 201):
            raise RuntimeError(f"Pages ビルド要求に失敗: {code} {resp}")
        log(f"Pages build 要求: status={resp.get('status') if isinstance(resp, dict) else resp}")
        deadline = time.time() + 90
        while time.time() < deadline:
            build = find_build(sha)
            if build:
                break
            time.sleep(5)
        if not build:
            raise RuntimeError(f"Pages ビルド要求後も commit {sha[:7]} のビルドが見つからない")

    # 完了待ち（最大5分）
    deadline = time.time() + 300
    while time.time() < deadline:
        build = find_build(sha) or build
        status = build.get("status") if build else None
        if status == "built":
            log(f"Pages build 完了: status=built duration={build.get('duration')}ms url={build.get('url')}")
            write_summary(f"- Pages build: built（{build.get('duration')} ms）")
            return
        if status == "errored":
            raise RuntimeError(f"Pages build が errored: {build.get('error')}")
        time.sleep(10)
    raise RuntimeError(f"Pages build が時間内に built にならない: status={build.get('status') if build else None}")


def main() -> int:
    started = time.time()
    now = datetime.now(JST)
    log(f"sync start {now.isoformat()} repo={REPO} dry_run={DRY_RUN}")
    if not (Path("card-market")).is_dir():
        raise RuntimeError("card-market/ が見つからない（checkout に失敗？）")

    changed: dict[str, bytes] = {}
    metas: dict[str, dict] = {}
    same: list[str] = []
    failed: dict[str, str] = {}  # 取得・検証に失敗してスキップしたファイル（他のファイルの同期は続ける）
    for name, spec in DATA_FILES.items():
        url = f"{SRC_BASE}/{name}"
        local_path = DST_DIR / name
        current = local_path.read_bytes() if local_path.exists() else b""
        try:
            remote = http_get(url)
            if remote == current:
                same.append(name)
                log(f"[same] {name} ({len(remote)} bytes)")
                continue
            meta = validate(name, remote, current)
        except ValidationError as err:
            failed[name] = str(err)
            log(f"[skipped] {name}: {err}")
            continue
        metas[name] = meta
        changed[name] = remote
        log(f"[changed] {name}: {len(current)} -> {len(remote)} bytes {meta}")

    # --- 価格履歴シードの増分マージ（prices-latest.js の新規観測日を追記） ---
    seed_path = DST_DIR / HISTORY_FILE
    pl_path = DST_DIR / "prices-latest.js"
    pl_bytes = changed.get("prices-latest.js")
    if pl_bytes is None and pl_path.exists():
        pl_bytes = pl_path.read_bytes()
    if seed_path.exists() and pl_bytes is not None:
        seed_bytes = seed_path.read_bytes()
        try:
            merged = merge_and_validate_history(seed_bytes, pl_bytes)
        except ValidationError as err:
            failed[HISTORY_FILE] = str(err)
            log(f"[skipped] {HISTORY_FILE}: {err}")
            merged = None
        else:
            if merged is None:
                log(f"[same] {HISTORY_FILE} (新規観測日なし)")
            else:
                new_seed, hmeta = merged
                changed[HISTORY_FILE] = new_seed
                metas[HISTORY_FILE] = hmeta
                log(f"[changed] {HISTORY_FILE}: {len(seed_bytes)} -> {len(new_seed)} bytes {hmeta}")

    summary = [f"## CARD MARKET 巡回データ自動同期（{now.strftime('%Y-%m-%d %H:%M JST')}）", ""]
    if same:
        summary.append("- 変更なし: " + ", ".join(same))
    if failed:
        summary.append("- **検証失敗のためスキップ（要確認）**: " + " / ".join(
            f"{n}: {reason}" for n, reason in failed.items()
        ))
    if not changed:
        if failed:
            log("同期できる正常ファイルなし（失敗: " + ", ".join(failed) + "）。commit/push しません。")
            summary.append("- 結果: 全ファイル失敗（commit/push なし）")
            write_summary("\n".join(summary))
            return 1
        log("変更なし。commit/push しません。")
        summary.append("- 結果: 変更なし（commit/push なし）")
        write_summary("\n".join(summary))
        return 0

    summary.append("- 変更: " + ", ".join(
        f"{n} ({metas[n]['size']:,} bytes)" for n in changed
    ))
    if DRY_RUN:
        log("dry_run のため commit/push しません。")
        summary.append("- dry_run のため commit/push なし")
        write_summary("\n".join(summary))
        return 1 if failed else 0

    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")

    parts = []
    if "prices-latest.js" in metas:
        parts.append(f"prices {metas['prices-latest.js'].get('generatedAt', '')[:16].replace('T', ' ')}")
    for n in ("reservation-feed.js", "sale-latest.js"):
        if n in metas:
            parts.append(f"{n.split('-')[0]} {str(metas[n].get('latest', ''))[:16].replace('T', ' ')}")
    if HISTORY_FILE in metas:
        hm = metas[HISTORY_FILE]
        parts.append(f"history +{hm.get('rows_added', 0)} rows {','.join(hm.get('new_dates', []))} latest {hm.get('latest', '')}")
    message = (
        f"CARD MARKET: 公開版巡回データを自動同期 ({', '.join(changed.keys())}; "
        f"{now.strftime('%Y-%m-%d %H:%M JST')}"
        + (f"; {', '.join(parts)}" if parts else "")
        + ")"
    )
    log(f"commit message: {message}")
    sha, created = commit_and_push(changed, message)
    log(f"push 完了: {sha} (new_commit={created})")
    summary.append(f"- push: `{sha[:12]}`" + ("" if created else "（並行同期で既に反映済み）"))

    ensure_pages_build(sha)
    summary.append(f"- 所要: {time.time() - started:.0f} 秒")
    if failed:
        log("PARTIAL SYNC: 一部ファイルを検証失敗でスキップしました（他の正常ファイルは同期済み）: "
            + " / ".join(f"{n}: {reason}" for n, reason in failed.items()))
        summary.append("- 結果: 一部失敗（上記スキップあり）／正常ファイルは公開版へ反映済み")
        write_summary("\n".join(summary))
        return 1
    write_summary("\n".join(summary))
    log("sync done")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValidationError as err:
        log(f"VALIDATION FAILED: {err}")
        write_summary(f"## CARD MARKET 巡回データ自動同期\n\n- **検証失敗のため同期を中止しました（書き換えなし）**: {err}")
        sys.exit(1)
    except Exception as err:  # noqa: BLE001
        log(f"SYNC FAILED: {err}")
        write_summary(f"## CARD MARKET 巡回データ自動同期\n\n- **同期失敗**: {err}")
        sys.exit(1)
