#!/usr/bin/env python3
"""Epic Games Store と Steam の「期間限定で無料（受け取ればずっと遊べる）」ゲームを集めて
アプリ用の JSON (free-games.json) を作る。

使い方:
  python3 build_free_games.py <出力先.json>

- 標準ライブラリのみで動く（GitHub Actions から定期的に実行）
- 前回の JSON を読み、配布の履歴（過去の無料配布）を引き継ぐ
- あるストアの取得に失敗したときは、そのストアの前回のデータ（まだ終わっていないもの）を残す
- 中身が変わらなければファイルを書き換えない（毎回のコミットを避けるため）

データの取り方:
- Epic: 公式サイトが使っている freeGamesPromotions（ログイン不要）。開始・終了日時が入っている。
  無料期間中は定価が 0 になっているため、定価は取れない
- Steam: ストアの検索結果（価格が無料・セール中）から 100% オフのものを拾い、
  IStoreBrowseService/GetItems（ログイン・キー不要）で終了日時（free_to_keep_ends）・定価・画像・評価を取る。
- Epic のゲームは、Steam に同じ名前のゲームがあれば（storesearch で探す）Steam での評価と日本語の概要を付ける
  終了日時が取れないときはストアのページのカウントダウンから読む
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

SCHEMA = 1
HISTORY_MAX = 400
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
STEAM_COOKIE = "birthtime=0; lastagecheckage=1-0-1990; wants_mature_content=1; Steam_Language=japanese"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def now_utc():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def parse_iso(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return None


def get(url, headers=None, retries=3, timeout=30):
    h = {"User-Agent": UA, "Accept-Language": "ja,en;q=0.8"}
    h.update(headers or {})
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            last = e
            log(f"  retry {i + 1}/{retries}: {url[:100]} … {e}")
            time.sleep(2 * (i + 1))
    raise last


# ------------------------------------------------------------------ Epic
EPIC_API = "https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions?locale=ja&country=JP&allowCountries=JP"
EPIC_KIND = {"BASE_GAME": "game", "DLC": "dlc", "ADD_ON": "dlc", "BUNDLE": "bundle", "EDITION": "game"}


def epic_image(el):
    imgs = {i.get("type"): i.get("url") for i in el.get("keyImages") or [] if i.get("url")}
    for t in ("OfferImageWide", "DieselStoreFrontWide", "featuredMedia", "Thumbnail", "OfferImageTall", "DieselStoreFrontTall"):
        if imgs.get(t):
            return imgs[t]
    return next(iter(imgs.values()), None)


def epic_url(el):
    slug = None
    for m in (el.get("offerMappings") or []) + ((el.get("catalogNs") or {}).get("mappings") or []):
        if m.get("pageSlug"):
            slug = m["pageSlug"]
            break
    if not slug:
        s = el.get("productSlug") or ""
        if s and s != "[]":
            slug = s.split("/")[0]
    if not slug:
        s = el.get("urlSlug") or ""
        if s and not re.fullmatch(r"[0-9a-f]{32}", s):
            slug = s
    if not slug:
        return "https://store.epicgames.com/ja/free-games"
    kind = "bundles" if el.get("offerType") == "BUNDLE" else "p"
    return f"https://store.epicgames.com/ja/{kind}/{slug}"


def epic_free_offers(groups):
    """promotionalOffers / upcomingPromotionalOffers から、無料（0%の価格）の期間を取り出す"""
    out = []
    for g in groups or []:
        for o in g.get("promotionalOffers") or []:
            ds = o.get("discountSetting") or {}
            if ds.get("discountType") == "PERCENTAGE" and ds.get("discountPercentage") == 0:
                out.append((parse_iso(o.get("startDate")), parse_iso(o.get("endDate"))))
    return out


def fetch_epic(now):
    data = json.loads(get(EPIC_API))
    els = (((data.get("data") or {}).get("Catalog") or {}).get("searchStore") or {}).get("elements") or []
    if not els:
        # 空の結果は一時的な不具合とみなす（失敗として扱い、前回の配布中のゲームを残す）
        raise ValueError("Epic から空の結果が返りました")
    current, upcoming = [], []
    for el in els:
        promos = el.get("promotions") or {}
        price = (el.get("price") or {}).get("totalPrice") or {}
        fmt = price.get("fmtPrice") or {}
        base = {
            "store": "epic",
            "kind": EPIC_KIND.get(el.get("offerType"), "game"),
            "title": el.get("title") or "(名称不明)",
            "url": epic_url(el),
            "image": epic_image(el),
            "originalPrice": fmt.get("originalPrice") if price.get("originalPrice") else None,
            "seller": None if re.search(r"(?i)test account", (el.get("seller") or {}).get("name") or "") else (el.get("seller") or {}).get("name"),
            "description": (el.get("description") or "").strip()[:1000] or None,
        }
        if base["description"] and norm_title(base["description"]) == norm_title(base["title"]):
            base["description"] = None  # 名前と同じだけの説明は出さない
        key = f"epic:{el.get('namespace')}:{el.get('id')}"
        for start, end in epic_free_offers(promos.get("promotionalOffers")):
            if end and end <= now:
                continue
            # 価格が実際に 0 になっているかも見る（念のため。開始前の予告は除く）
            if start and start <= now and price.get("discountPrice") not in (0, None):
                log(f"  epic: skip (price not 0) {base['title']}")
                continue
            current.append({**base, "id": key, "start": iso(start), "end": iso(end)})
        for start, end in epic_free_offers(promos.get("upcomingPromotionalOffers")):
            if end and end <= now:
                continue
            upcoming.append({**base, "id": key, "start": iso(start), "end": iso(end)})
    return current, upcoming


# ------------------------------------------------------------------ Steam
STEAM_SEARCH = ("https://store.steampowered.com/search/results/?query=&start={start}&count=100"
                "&maxprice=free&specials=1&infinite=1&cc=JP&l=japanese&category1={cat}")
STEAM_CATS = {"998": "game", "21": "dlc"}
STEAM_ITEMS = "https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?input_json="
STEAM_ASSET_BASE = "https://shared.akamai.steamstatic.com/store_item_assets/"


def steam_search(cat):
    """検索結果から (appid, タイトル, 割引率) を返す"""
    found = {}
    for page in range(5):
        raw = get(STEAM_SEARCH.format(start=page * 100, cat=cat), {"Cookie": STEAM_COOKIE})
        data = json.loads(raw)
        rows = re.split(r'(?=<a\s[^>]*class="search_result_row)', data.get("results_html") or "")
        n = 0
        for row in rows:
            m = re.search(r'data-ds-appid="(\d+)"', row)
            if not m:
                continue
            n += 1
            appid = int(m.group(1))
            t = re.search(r'<span class="title">(.*?)</span>', row, re.S)
            d = re.search(r'discount_pct">\s*-?(\d+)%', row)
            pct = int(d.group(1)) if d else None
            found[appid] = (html.unescape(t.group(1)).strip() if t else None, pct)
        total = int(data.get("total_count") or 0)
        if n == 0 or (page + 1) * 100 >= total:
            break
    return found


def steam_items(appids):
    out = {}
    ids = list(appids)
    for i in range(0, len(ids), 50):
        req = {
            "ids": [{"appid": a} for a in ids[i:i + 50]],
            "context": {"language": "japanese", "country_code": "JP", "steam_realm": 1},
            "data_request": {"include_assets": True, "include_all_purchase_options": True, "include_basic_info": True,
                             "include_reviews": True},
        }
        raw = get(STEAM_ITEMS + urllib.parse.quote(json.dumps(req, separators=(",", ":"))))
        for it in ((json.loads(raw).get("response") or {}).get("store_items") or []):
            if it.get("appid"):
                out[int(it["appid"])] = it
    return out


def steam_review(it, appid):
    """GetItems の reviews から評価を取り出す（score は 1〜9：9 が「圧倒的に好評」）"""
    r = it.get("reviews") or {}
    sm = r.get("summary_filtered") or r.get("summary_unfiltered") or {}
    if not sm.get("review_count"):
        return None
    return {"score": sm.get("review_score"), "percent": sm.get("percent_positive"),
            "count": sm.get("review_count"), "source": "steam", "appid": appid}


HAS_JA = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
EDITION = re.compile(r"\s*[-:–]?\s*(digital\s+)?(deluxe|standard|complete|definitive|ultimate|gold|goty|game of the year|enhanced|"
                     r"special|anniversary|director'?s cut|remastered)(\s+edition)?\s*$")


def norm_title(t, strip_edition=False):
    import unicodedata
    t = unicodedata.normalize("NFKC", re.sub(r"[™®©]", "", t or "")).lower().strip()
    if strip_edition:
        t = EDITION.sub("", t)
    return re.sub(r"[^0-9a-z\u3040-\u30ff\u4e00-\u9fff]+", "", t)


def steam_find_app(title):
    """Epic のゲームと同じ名前のゲームを Steam で探す（見つからなければ None）"""
    import unicodedata
    plain = unicodedata.normalize("NFKC", re.sub(r"[™®©]", "", title)).strip()
    terms = [plain]
    short = EDITION.sub("", plain.lower())
    if short and short != plain.lower():
        terms.append(short)
    for term in terms:
        raw = get("https://store.steampowered.com/api/storesearch/?term=" + urllib.parse.quote(term) + "&l=english&cc=JP", retries=2)
        cands = [x for x in (json.loads(raw).get("items") or []) if x.get("type") == "app" and x.get("id")]
        log(f"    search '{term}': {[x.get('name') for x in cands[:5]]}")
        for strip in (False, True):
            want = norm_title(title, strip)
            for x in cands:
                if want and norm_title(x.get("name"), strip) == want:
                    return int(x["id"])
    return None


def enrich_epic(items):
    """Epic のゲームに、Steam での評価と日本語の概要を付ける（取れなくても Epic の取得は失敗にしない）"""
    titles = {}
    for x in items:
        if x["store"] == "epic" and not re.search(r"(?i)mystery game", x["title"]):
            titles.setdefault(x["title"], []).append(x)
    found = {}
    for title in titles:
        try:
            appid = steam_find_app(title)
        except Exception as e:  # noqa: BLE001
            log(f"  epic→steam search failed: {title}: {e}")
            continue
        log(f"  epic→steam: {title} → {appid}")
        if appid:
            found[title] = appid
    if not found:
        return
    info = steam_items(set(found.values()))
    for title, appid in found.items():
        it = info.get(appid) or {}
        rv = steam_review(it, appid)
        desc = ((it.get("basic_info") or {}).get("short_description") or "").strip()[:1000]
        for x in titles[title]:
            if rv:
                x["review"] = rv
            x["steamUrl"] = f"https://store.steampowered.com/app/{appid}/"
            if desc and HAS_JA.search(desc) and not HAS_JA.search(x.get("description") or ""):
                x["description"] = desc


def steam_page_end(appid):
    """ストアのページのカウントダウンから終了日時を読む（GetItems で取れなかったとき）"""
    try:
        page = get(f"https://store.steampowered.com/app/{appid}/?l=japanese&cc=JP", {"Cookie": STEAM_COOKIE}, retries=2)
    except Exception as e:  # noqa: BLE001
        log(f"  steam page {appid}: {e}")
        return None
    m = re.search(r"InitDailyDealTimer\(\s*\$DiscountCountdown\s*,\s*(\d{9,})", page)
    if m:
        return datetime.fromtimestamp(int(m.group(1)), timezone.utc)
    return None


def steam_image(it, appid):
    a = it.get("assets") or {}
    fmt, name = a.get("asset_url_format"), a.get("header") or a.get("main_capsule")
    if fmt and name:
        return STEAM_ASSET_BASE + fmt.replace("${FILENAME}", name)
    return f"https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{appid}/header.jpg"


def free_option(it):
    """100% オフになっている購入方法を探す"""
    opts = [o for o in [it.get("best_purchase_option")] + list(it.get("purchase_options") or []) if o]
    for o in opts:
        if o.get("is_free_to_keep"):
            return o
    for o in opts:
        if not o:
            continue
        if str(o.get("final_price_in_cents")) == "0" and int(o.get("original_price_in_cents") or 0) > 0:
            return o
    return None


def fetch_steam(now):
    found = {}
    for cat, kind in STEAM_CATS.items():
        for appid, (title, pct) in steam_search(cat).items():
            if pct is not None and pct < 100:
                continue
            found.setdefault(appid, (title, kind, pct))
    log(f"  steam: search candidates {len(found)}")
    items = steam_items(found.keys()) if found else {}
    current = []
    for appid, (title, kind, pct) in found.items():
        it = items.get(appid) or {}
        opt = free_option(it)
        if not opt and pct != 100:
            continue
        end = None
        if (opt or {}).get("free_to_keep_ends"):
            end = datetime.fromtimestamp(int(opt["free_to_keep_ends"]), timezone.utc)
        for d in [] if end else (opt or {}).get("active_discounts") or []:
            if d.get("discount_end_date"):
                end = datetime.fromtimestamp(int(d["discount_end_date"]), timezone.utc)
        if not end:
            end = steam_page_end(appid)
        if end and end <= now:
            continue
        basic = it.get("basic_info") or {}
        current.append({
            "id": f"steam:{appid}",
            "store": "steam",
            "kind": kind,
            "title": it.get("name") or title or f"App {appid}",
            "url": f"https://store.steampowered.com/app/{appid}/",
            "image": steam_image(it, appid),
            "originalPrice": (opt or {}).get("formatted_original_price"),
            "seller": ((basic.get("publishers") or [{}])[0] or {}).get("name") or None,
            "description": (basic.get("short_description") or "").strip()[:1000] or None,
            "review": steam_review(it, appid),
            "start": None,
            "end": iso(end),
        })
    return current


# ------------------------------------------------------------------ まとめ
FETCHERS = {"epic": fetch_epic, "steam": fetch_steam}


def sort_key(x):
    return (x.get("end") or "9999", x.get("title") or "")


def main(out_path):
    now = now_utc()
    try:
        with open(out_path, encoding="utf-8") as f:
            prev = json.load(f)
    except (OSError, ValueError):
        prev = {}
    prev_current = prev.get("current") or []
    prev_upcoming = prev.get("upcoming") or []
    prev_sources = prev.get("sources") or {}

    current, upcoming, sources = [], [], {}
    for name, fn in FETCHERS.items():
        log(f"[{name}]")
        try:
            res = fn(now)
            cur, up = res if isinstance(res, tuple) else (res, [])
            current += cur
            upcoming += up
            sources[name] = {"ok": True, "lastSuccess": iso(now), "count": len(cur)}
            log(f"  ok: current {len(cur)}, upcoming {len(up)}")
        except Exception as e:  # noqa: BLE001
            log(f"  FAILED: {e!r}")
            keep = lambda x: x.get("store") == name and not ((parse_iso(x.get("end")) or now.replace(year=9999)) <= now)  # noqa: E731
            current += [x for x in prev_current if keep(x)]
            upcoming += [x for x in prev_upcoming if keep(x)]
            ps = prev_sources.get(name) or {}
            sources[name] = {"ok": False, "lastSuccess": ps.get("lastSuccess"), "error": str(e)[:200],
                             "count": sum(1 for x in current if x["store"] == name)}

    # 同じものが2回入らないように
    def dedup(lst):
        seen, out = set(), []
        for x in lst:
            k = (x["id"], x.get("start"), x.get("end"))
            if k not in seen:
                seen.add(k)
                out.append(x)
        return sorted(out, key=sort_key)
    current, upcoming = dedup(current), dedup(upcoming)
    if sources.get("epic", {}).get("ok"):
        log("[epic → steam の評価]")
        try:
            enrich_epic(current + upcoming)
        except Exception as e:  # noqa: BLE001
            log(f"  FAILED: {e!r}")

    # 履歴：これまでに無料になったもの（今無料のものも含む）
    history = {(h["id"], h.get("start") or h.get("firstSeen")): h for h in prev.get("history") or []}
    by_id = {}
    for h in history.values():
        by_id.setdefault(h["id"], []).append(h)
    cur_ids = set()
    for x in current:
        cur_ids.add(x["id"])
        # 同じ配布（同じ id で、終わっていないもの）があれば更新、なければ追加
        match = None
        for h in by_id.get(x["id"], []):
            if h.get("start") == x.get("start") and (x.get("start") or not h.get("ended")):
                match = h
                break
        if match is None:
            match = {"firstSeen": iso(now)}
            history[(x["id"], x.get("start") or match["firstSeen"])] = match
            by_id.setdefault(x["id"], []).append(match)
        for k in ("id", "store", "kind", "title", "url", "image", "originalPrice", "start", "end"):
            match[k] = x.get(k)
        match.pop("ended", None)
    # 前回まであったのに消えたもの：終了日時が無ければ「今ごろ終わった」として記録
    for h in history.values():
        if h["id"] in cur_ids or h.get("ended"):
            continue
        end = parse_iso(h.get("end"))
        if end and end > now and sources.get(h["store"], {}).get("ok"):
            h["end"] = iso(now)
            h["endApprox"] = True
        elif not end:
            h["end"] = iso(now)
            h["endApprox"] = True
        h["ended"] = True
    hist = sorted(history.values(), key=lambda h: h.get("start") or h.get("firstSeen") or "", reverse=True)[:HISTORY_MAX]

    out = {
        "schema": SCHEMA,
        "updatedAt": iso(now),
        "sources": sources,
        "current": current,
        "upcoming": upcoming,
        "history": hist,
    }

    def comparable(d):
        d = json.loads(json.dumps(d))
        d.pop("updatedAt", None)
        for s in (d.get("sources") or {}).values():
            s.pop("lastSuccess", None)
        return d
    if prev and comparable(prev) == comparable(out):
        log("変更なし（書き換えません）")
        return
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    log(f"書き出し: current {len(current)}, upcoming {len(upcoming)}, history {len(hist)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1])
