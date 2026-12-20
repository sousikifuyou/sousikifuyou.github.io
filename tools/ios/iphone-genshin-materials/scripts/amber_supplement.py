#!/usr/bin/env python3
"""genshin-db に無いキャラ・武器・素材・画像名を Project Amber (gi.yatta.moe) から集め、補助データ JSON を作る。

使い方:
  python3 amber_supplement.py <genshin-db の data.min.json> <出力先 amber-supplement.json>

genshin-db の更新が遅れているあいだ、新キャラ・新武器を表示するための補助。
出力は build_genshin_data.py の 4 番目の引数に渡すと、genshin-db のデータに足される
（genshin-db にあるものは genshin-db を優先し、ここで上書きはしない）。
Project Amber の非公開 API を使うため、取得に失敗したら何も出力せずに終了コード 1 で終わる
（ワークフロー側は失敗しても genshin-db だけでデータを作る）。標準ライブラリのみで動作する。
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

API = "https://gi.yatta.moe/api/v2/jp"
UA = "Mozilla/5.0 (compatible; genshin-materials-updater/1.0)"

ELEMENT = {"Fire": "ELEMENT_PYRO", "Water": "ELEMENT_HYDRO", "Electric": "ELEMENT_ELECTRO", "Ice": "ELEMENT_CRYO",
           "Wind": "ELEMENT_ANEMO", "Rock": "ELEMENT_GEO", "Grass": "ELEMENT_DENDRO"}
TRAVELER_IDS = (10000005, 10000007)
MORA = 202
CROWN = 104319  # 知恵の冠
# 新しい版とみなす日数（同じ版の中の後半ガチャは約3週間後。版は約6週間ごと）
NEW_VERSION_DAYS = 35


# Amber の配信（Cloudflare）は古い応答を長く（最大16日）キャッシュしており、送り方によっては
# 新キャラの入る前の一覧が返る（2026-12-20 に起きた）。日付入りのパラメータを付けて毎日新しく取る
CACHE_BUST = datetime.now(timezone.utc).strftime("%Y%m%d")


def fetch(path):
    req = urllib.request.Request(f"{API}/{path}?vh={CACHE_BUST}",
                                 headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["data"]
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def key_of(route, used):
    k = re.sub(r"[^a-z0-9]", "", (route or "").lower()) or "unknown"
    base, n = k, 2
    while k in used:
        k, n = f"{base}{n}", n + 1
    used.add(k)
    return k


def cost_list(promote, names):
    """Amber の {costItems: {id: 個数}, coinCost} を genshin-db の [{id, name, count}] の形にする。"""
    row = []
    if promote.get("coinCost"):
        row.append({"id": MORA, "name": "モラ", "count": promote["coinCost"]})
    for i, n in (promote.get("costItems") or {}).items():
        row.append({"id": int(i), "name": (names.get(i) or {}).get("name", str(i)), "count": n})
    return row


def version_guesser(gdb_ver_by_id, release_by_id):
    """genshin-db の版数と Amber の実装日の対応から、実装日 → 版数を推定する関数を作る。"""
    start = {}  # 版数 → その版の最初の実装日
    for i, v in gdb_ver_by_id.items():
        r = release_by_id.get(i)
        if r and re.match(r"^\d+\.\d+$", str(v)):
            start[v] = min(start.get(v, r), r)
    order = sorted(start, key=lambda v: tuple(map(int, v.split("."))))

    def guess(ts):
        cands = [v for v in order if start[v] <= ts]
        if not cands:
            return ""
        v = cands[-1]
        if ts - start[v] >= NEW_VERSION_DAYS * 86400:
            major, minor = map(int, v.split("."))
            return f"{major}.{minor + 1}"
        return v
    return guess


def build(raw):
    ja = raw["data"]["Japanese"]
    vers = raw.get("version", {})
    images = raw.get("image", {})

    gdb_chars = {v["id"]: k for k, v in ja["characters"].items() if v.get("id")}
    gdb_weapons = {v["id"]: k for k, v in ja["weapons"].items() if v.get("id")}
    gdb_mats = {v["id"] for v in ja["materials"].values()}

    av = fetch("avatar")["items"]
    wp = fetch("weapon")["items"]

    # ---- 版数の推定・地域名の対応（genshin-db と Amber の両方にあるキャラから作る） ----
    release = {v["id"]: v["release"] for v in av.values() if isinstance(v.get("id"), int) and v.get("release")}
    guess_version = version_guesser(
        {i: vers.get("characters", {}).get(k, "") for i, k in gdb_chars.items()}, release)
    region_map = {}
    for v in av.values():
        k = gdb_chars.get(v.get("id"))
        if k and v.get("region") and ja["characters"][k].get("region"):
            region_map.setdefault(v["region"], ja["characters"][k]["region"])

    out = {"characters": {}, "weapons": {}, "materials": [], "charIcons": {}, "weaponIcons": {}}
    used_keys = set(ja["characters"]) | set(ja["weapons"])
    need_mats = set()

    # ---- genshin-db にあるが画像名が無いキャラ・武器 ----
    for v in av.values():
        k = gdb_chars.get(v.get("id"))
        if k and not (images.get("characters", {}).get(k) or {}).get("filename_icon") and v.get("icon"):
            out["charIcons"][k] = v["icon"]
    for v in wp.values():
        k = gdb_weapons.get(v.get("id"))
        if k and not (images.get("weapons", {}).get(k) or {}).get("filename_icon") and v.get("icon"):
            out["weaponIcons"][k] = v["icon"]

    # ---- genshin-db に無いキャラ（旅人を除く。未実装・ベータも入れる：先に素材を集められるように） ----
    for v in av.values():
        i = v.get("id")
        if not isinstance(i, int) or i in TRAVELER_IDS or i in gdb_chars or v.get("element") not in ELEMENT:
            continue
        d = fetch(f"avatar/{i}")
        names = d.get("items") or {}
        promote = (d.get("upgrade") or {}).get("promote") or []
        asc = {f"ascend{p['promoteLevel']}": cost_list(p, names) for p in promote if p.get("promoteLevel")}
        tal = {}
        for t in (d.get("talent") or {}).values():
            pr = t.get("promote") or {}
            if (pr.get("2") or {}).get("costItems"):
                tal = {f"lvl{n}": cost_list(pr[str(n)], names) for n in range(2, 11) if str(n) in pr}
                break
        # genshin-db と同じ並びにそろえる（突破: 宝石・ボス・特産・敵素材、天賦: 本・敵素材・週ボス・知恵の冠）
        asc_rank = {104: 1, 113: 2, 101: 3, 112: 4}
        for row in asc.values():
            row.sort(key=lambda x: 0 if x["id"] == MORA else asc_rank.get(x["id"] // 1000, 5))
        tal_rank = {104: 1, 112: 2, 113: 3}
        for row in tal.values():
            row.sort(key=lambda x: 0 if x["id"] == MORA else 4 if x["id"] == CROWN else tal_rank.get(x["id"] // 1000, 5))
        key = key_of(v.get("route"), used_keys)
        out["characters"][key] = {
            "id": i, "name": v["name"], "elementType": ELEMENT[v["element"]], "weaponType": v.get("weaponType", ""),
            "rarity": v.get("rank"), "region": region_map.get(v.get("region"), ""),
            "costs": asc, "talentCosts": tal, "icon": v.get("icon"),
            "version": guess_version(v["release"]) if v.get("release") else "",
            "release": datetime.fromtimestamp(v["release"], timezone.utc).strftime("%Y-%m-%d") if v.get("release") else "",
        }
        for row in list(asc.values()) + list(tal.values()):
            need_mats.update(x["id"] for x in row)

    # ---- genshin-db に無い武器（★3以上。武器スキン・変化形態を除く。未実装・ベータも入れる） ----
    latest = max([c["version"] for c in out["characters"].values() if c["version"]] +
                 [v for v in vers.get("characters", {}).values() if re.match(r"^\d+\.\d+$", str(v))],
                 key=lambda v: tuple(map(int, v.split("."))), default="")
    stat_text = {w.get("mainStatType"): w.get("mainStatText") for w in ja["weapons"].values() if w.get("mainStatType")}
    for v in wp.values():
        i = v.get("id")
        if not isinstance(i, int) or i in gdb_weapons or i >= 100000 or v.get("isWeaponSkin"):
            continue
        if (v.get("rank") or 0) < 3:
            continue
        d = fetch(f"weapon/{i}")
        names = d.get("items") or {}
        up = d.get("upgrade") or {}
        asc = {}
        for p in up.get("promote") or []:
            if not p.get("promoteLevel"):
                continue
            row = cost_list(p, names)
            # genshin-db と同じ並び [モラ, 武器突破素材(114xxx), 精鋭素材, 敵素材] にする（精鋭素材の方が個数が多い）
            mora = [x for x in row if x["id"] == MORA]
            book = [x for x in row if x["id"] // 1000 == 114]
            rest = sorted([x for x in row if x["id"] != MORA and x["id"] // 1000 != 114], key=lambda x: -x["count"])
            asc[f"ascend{p['promoteLevel']}"] = mora + book + rest
        sub = next((p for p in up.get("prop") or [] if p.get("propType") == v.get("specialProp")), None)
        substat = ""
        if sub and stat_text.get(sub["propType"]):
            val = sub["initValue"]
            num = (f"{val * 100:.1f}".rstrip("0").rstrip(".") + "%") if val < 1 else f"{round(val)}"
            substat = f"{stat_text[sub['propType']]} {num}"
        affix = next(iter((d.get("affix") or {}).values()), {})
        key = key_of(v.get("route"), used_keys)
        out["weapons"][key] = {
            "id": i, "name": v["name"], "rarity": v.get("rank"), "weaponType": v.get("type", ""),
            "substat": substat, "effectName": affix.get("name", ""), "costs": asc, "icon": v.get("icon"),
            "version": latest,
        }
        for row in asc.values():
            need_mats.update(x["id"] for x in row)

    # ---- genshin-db の素材一覧に無い素材（新キャラ・新武器の分と、genshin-db のキャラ・武器が使う未登録素材） ----
    def walk(costs):
        for row in (costs or {}).values():
            need_mats.update(x["id"] for x in row or [])
    for c in ja["characters"].values():
        walk(c.get("costs"))
    for t in ja["talents"].values():
        walk(t.get("costs"))
    for w in ja["weapons"].values():
        walk(w.get("costs"))
    for mid in sorted(need_mats - gdb_mats - {MORA}):
        m = fetch(f"material/{mid}")
        typ = m.get("type") or ""
        mat = {"id": mid, "name": m.get("name", str(mid)), "rarity": m.get("rank"), "typeText": typ,
               "sources": [s["name"] for s in m.get("source") or [] if s.get("name")], "icon": m.get("icon")}
        if "特産" in typ:
            mat["category"] = "EXCHANGE"
        out["materials"].append(mat)
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        raw = json.load(f)
    try:
        out = build(raw)
    except Exception as e:  # Amber の API の変更・停止など。genshin-db だけで続ける
        print(f"Project Amber から取得できませんでした: {e!r}", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"wrote {sys.argv[2]}: {len(out['characters'])} characters "
          f"({', '.join(c['name'] + ' ' + c['version'] for c in out['characters'].values())}), "
          f"{len(out['weapons'])} weapons ({', '.join(w['name'] for w in out['weapons'].values())}), "
          f"{len(out['materials'])} materials, icons: {len(out['charIcons'])} chars / {len(out['weaponIcons'])} weapons")


if __name__ == "__main__":
    main()
