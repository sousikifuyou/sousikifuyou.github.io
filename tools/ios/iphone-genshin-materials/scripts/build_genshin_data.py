#!/usr/bin/env python3
"""genshin-db の data.min.json から、アプリ用の軽量 JSON (genshin-data.json) を生成する。

使い方:
  python3 build_genshin_data.py <data.min.json> <出力先.json> [genshin-dbのバージョン] [amber-supplement.json]

4 番目の引数に amber_supplement.py の出力を渡すと、genshin-db に無いキャラ・武器・素材・画像名を
Project Amber のデータで補う（genshin-db にあるものは genshin-db を優先）。

genshin-db (https://github.com/theBowja/genshin-db) は npm で配布されている
原神データベース。パッケージ内の src/min/data.min.json を直接読むだけで、
パッケージのコードは実行しない。標準ライブラリのみで動作する。
"""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

DAY = {"月曜": "Mon", "火曜": "Tue", "水曜": "Wed", "木曜": "Thu", "金曜": "Fri", "土曜": "Sat", "日曜": "Sun"}
DAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
ELEMENT = {
    "ELEMENT_PYRO": "Pyro", "ELEMENT_HYDRO": "Hydro", "ELEMENT_ELECTRO": "Electro", "ELEMENT_CRYO": "Cryo",
    "ELEMENT_ANEMO": "Anemo", "ELEMENT_GEO": "Geo", "ELEMENT_DENDRO": "Dendro",
}
WEAPON = {
    "WEAPON_SWORD_ONE_HAND": "Sword", "WEAPON_CLAYMORE": "Claymore", "WEAPON_POLE": "Polearm",
    "WEAPON_BOW": "Bow", "WEAPON_CATALYST": "Catalyst",
}
TRAVELER_ELEMENT = {
    "traveleranemo": "Anemo", "travelergeo": "Geo", "travelerelectro": "Electro", "travelerdendro": "Dendro",
    "travelerhydro": "Hydro", "travelerpyro": "Pyro", "travelercryo": "Cryo",
}
ELEMENT_JA = {"Pyro": "炎", "Hydro": "水", "Electro": "雷", "Cryo": "氷", "Anemo": "風", "Geo": "岩", "Dendro": "草"}

# 漢字を含む名前の読み（ひらがな）。アプリのあいまい検索用。genshin-db には読みが無いため手動で管理。
# 新しい漢字名のキャラが増えたらここに追加する（無くても名前・英語キーでは検索できる）。
NAME_READINGS = {
    "aratakiitto": "あらたきいっと", "baizhu": "びゃくじゅつ", "beidou": "ほくと", "chiori": "ちおり",
    "chongyun": "ちょううん", "gaming": "かみん かめい", "ganyu": "かんう", "hutao": "ふーたお",
    "kaedeharakazuha": "かえではらかずは", "kamisatoayaka": "かみさとあやか", "kamisatoayato": "かみさとあやと",
    "keqing": "こくせい", "kirara": "きらら", "kujousara": "くじょうさら", "kukishinobu": "くきしのぶ",
    "lanyan": "らんやん", "ningguang": "ぎょうこう", "qiqi": "なな", "raidenshogun": "らいでんしょうぐん",
    "sangonomiyakokomi": "さんごのみやここみ", "sayu": "さゆ", "shenhe": "しんかく",
    "shikanoinheizou": "しかのいんへいぞう", "wanderer": "ほうろうしゃ", "xiangling": "しゃんりん こうりん",
    "xianyun": "かんうん", "xiao": "しょう", "xingqiu": "ゆくあき", "xinyan": "しんえん", "yaemiko": "やえみこ",
    "yanfei": "えんひ", "yelan": "いぇらん", "yoimiya": "よいみや", "yumemizukimizuki": "ゆめみづきみずき",
    "yunjin": "うんきん", "zhongli": "しょうり", "zibai": "ずーばい じはく",
}

TYPE_TALENT_BOOK = "キャラクター天賦素材"
TYPE_WEAPON_MAT = "武器突破素材"
TYPE_GEM = "キャラクター突破素材"
TYPE_BOSS = "キャラクター育成素材"   # 通常ボス素材・週ボス素材
TYPE_COMMON = "キャラと武器育成素材"  # 雑魚敵ドロップ


def slug(s):
    s = re.sub(r"['’]", "", s.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def days_of(item):
    return sorted({DAY[d] for d in item.get("daysOfWeek", []) if d in DAY}, key=DAY_ORDER.index)


def merge_supplement(raw, sup):
    """Project Amber の補助データを genshin-db の形のまま raw に足す。足した名前の一覧を返す。"""
    ja = raw["data"]["Japanese"]
    vers = raw.setdefault("version", {})
    images = raw.setdefault("image", {})
    have_mats = {v["id"] for v in ja["materials"].values()}
    for m in sup.get("materials", []):
        if m["id"] in have_mats:
            continue
        ja["materials"][f"amber{m['id']}"] = {k: v for k, v in m.items() if k != "icon"}
        images.setdefault("materials", {})[f"amber{m['id']}"] = {"filename_icon": m.get("icon")}
    for key, icon in sup.get("charIcons", {}).items():
        if key in ja["characters"]:
            images.setdefault("characters", {}).setdefault(key, {})["filename_icon"] = icon
    for key, icon in sup.get("weaponIcons", {}).items():
        if key in ja["weapons"]:
            images.setdefault("weapons", {}).setdefault(key, {})["filename_icon"] = icon
    added = {"characters": [], "weapons": []}
    have_chars = {v.get("id") for v in ja["characters"].values()}
    for key, c in sup.get("characters", {}).items():
        if c["id"] in have_chars or key in ja["characters"]:
            continue
        ja["characters"][key] = {k: c[k] for k in ("id", "name", "elementType", "weaponType", "rarity", "region", "costs")}
        ja["talents"][key] = {"costs": c.get("talentCosts") or {}}
        images.setdefault("characters", {})[key] = {"filename_icon": c.get("icon")}
        vers.setdefault("characters", {})[key] = c.get("version", "")
        added["characters"].append(c["name"])
    have_weapons = {v.get("id") for v in ja["weapons"].values()}
    for key, w in sup.get("weapons", {}).items():
        if w["id"] in have_weapons or key in ja["weapons"]:
            continue
        stat, _, val = (w.get("substat") or "").rpartition(" ")
        ja["weapons"][key] = {"id": w["id"], "name": w["name"], "rarity": w.get("rarity"),
                              "weaponType": w.get("weaponType", ""), "mainStatText": stat, "baseStatText": val,
                              "effectName": w.get("effectName", ""), "costs": w.get("costs") or {}}
        images.setdefault("weapons", {})[key] = {"filename_icon": w.get("icon")}
        vers.setdefault("weapons", {})[key] = w.get("version", "")
        added["weapons"].append(w["name"])
    return added


def build(raw, source_version, supplement=None):
    ja = raw["data"]["Japanese"]
    en = raw["data"]["English"]
    versions = raw.get("version", {})
    mats = {v["id"]: v for v in ja["materials"].values()}
    en_mats = {v["id"]: v for v in en["materials"].values()}
    domains = {v["id"]: v for v in ja["domains"].values()}

    # ---- アイコン（画像ファイル名。例: UI_ItemIcon_104332。画像本体はアプリ側で配信サーバーから読む） ----
    images = raw.get("image", {})
    img_chars, img_mats, img_weapons = (images.get(k, {}) for k in ("characters", "materials", "weapons"))
    mat_icon_by_id = {v["id"]: (img_mats.get(k) or {}).get("filename_icon") for k, v in ja["materials"].items()}
    item_icons = {}  # 素材名 → ファイル名（アプリで使う素材だけ）
    used_items = {}  # 素材名 → 素材データ（入手方法の出力用）

    def reg(item):
        used_items.setdefault(item["name"], item)
        # 素材一覧に未登録の新素材は、ゲームの命名規則（UI_ItemIcon_ID）でアイコン名を補う
        icon = mat_icon_by_id.get(item["id"]) or (f"UI_ItemIcon_{item['id']}" if item.get("_stub") else None)
        if icon:
            item_icons[item["name"]] = icon
        return item["name"]

    def char_icon(key):
        return (img_chars.get(key) or {}).get("filename_icon")

    def region_of(item):
        return domains.get(item.get("dropDomainId"), {}).get("regionName", "")

    # ---- 曜日素材のシリーズ（同シリーズは id が連番: レア度最低の id を代表にする） ----
    def series(type_text, key_fn):
        fam = defaultdict(list)
        for v in mats.values():
            if v.get("typeText") == type_text and v.get("daysOfWeek"):
                fam[v["id"] - (v.get("rarity", 2) - 2)].append(v)
        out, id2key = [], {}
        for base_id in sorted(fam):
            items = sorted(fam[base_id], key=lambda x: x.get("rarity", 0))
            low = items[0]
            key = key_fn(low, items)
            out.append({
                "key": key,
                "name": key_fn.name_ja(low, items),
                "region": region_of(low),
                "days": days_of(low),
                "items": [reg(x) for x in items],
                "icon": mat_icon_by_id.get(items[-1]["id"]),
            })
            for x in items:
                id2key[x["id"]] = key
        return out, id2key

    class TalentKey:
        def __call__(self, low, items):
            en_name = en_mats.get(low["id"], {}).get("name", "")
            return slug(re.sub(r"^Teachings of (the )?", "", en_name)) or str(low["id"])

        @staticmethod
        def name_ja(low, items):
            m = re.search(r"「[^」]+」", low["name"])
            return m.group(0) if m else low["name"]

    class WeaponKey:
        def __call__(self, low, items):
            return slug(en_mats.get(low["id"], {}).get("name", "")) or str(low["id"])

        @staticmethod
        def name_ja(low, items):
            return items[-1]["name"]  # 最高レア名（例: 遠海夷地の金枝）

    talent_series, talent_id2key = series(TYPE_TALENT_BOOK, TalentKey())
    weapon_series, weapon_id2key = series(TYPE_WEAPON_MAT, WeaponKey())

    # ---- 素材分類ヘルパー ----
    # genshin-db の素材一覧に未登録の新素材（実装直後のキャラで起きる）は、ID の番号帯から種類を推定する
    #   101xxx: 地域特産 / 112xxx: 敵ドロップ素材 / 113xxx: ボス素材（突破は通常ボス、天賦は週ボス）
    def stub(it):
        prefix = it["id"] // 1000
        guess = {101: {"category": "EXCHANGE", "typeText": "地域の特産"},
                 112: {"typeText": TYPE_COMMON}, 113: {"typeText": TYPE_BOSS}}.get(prefix, {})
        return {"id": it["id"], "name": it["name"], "_stub": True, **guess}

    def collect(cost_groups):
        seen, out = set(), []
        for group in cost_groups:
            for it in group or []:
                if it["id"] in seen or it["id"] == 202:  # 202 = モラ
                    continue
                seen.add(it["id"])
                out.append(mats.get(it["id"]) or stub(it))
        return out

    def pick(items, type_text, highest=True, exclude_days=False, rarity=None):
        c = [x for x in items if x.get("typeText") == type_text]
        if exclude_days:
            c = [x for x in c if not x.get("daysOfWeek")]
        if rarity is not None:
            c = [x for x in c if x.get("rarity") == rarity]
        if not c:
            return None
        # 同系統の素材は ID がレア度順に並ぶので、未登録素材（レア度不明）も含めて ID 順で比べる
        c.sort(key=lambda x: (x.get("rarity") or 0, x["id"]) if not any(y.get("_stub") for y in c) else x["id"])
        return reg(c[-1] if highest else c[0])

    def talent_info(tal):
        costs = (tal or {}).get("costs", {})
        items = collect(costs.values())
        books = []
        for x in items:
            k = talent_id2key.get(x["id"])
            if k and k not in books:
                books.append(k)
        return {
            "talentBooks": books,
            "weeklyBoss": pick(items, TYPE_BOSS, rarity=5) or pick(items, TYPE_BOSS),
            "talentCommon": pick(items, TYPE_COMMON, highest=False),
        }

    def ascension_info(ch):
        items = collect((ch.get("costs") or {}).values())
        local = [reg(x) for x in items if x.get("category") == "EXCHANGE" or "特産" in (x.get("typeText") or "")]
        return {
            "gem": pick(items, TYPE_GEM),
            "boss": pick(items, TYPE_BOSS, rarity=4) or pick(items, TYPE_BOSS),
            "local": local[0] if local else None,
            "common": pick(items, TYPE_COMMON, highest=False),
        }

    # 段階ごとの必要数（突破: ascend1〜6、天賦: lvl2〜10）。[[素材名, 個数], ...] の配列を段階順に並べる
    def level_costs(costs, keys):
        out = []
        for k in keys:
            row = []
            for it in (costs or {}).get(k) or []:
                name = it["name"] if it["id"] == 202 else reg(mats.get(it["id"]) or stub(it))
                row.append([name, it["count"]])
            out.append(row)
        return out
    ASC_KEYS = [f"ascend{i}" for i in range(1, 7)]
    TAL_KEYS = [f"lvl{i}" for i in range(2, 11)]

    char_ver = versions.get("characters", {})
    characters = []
    for key, ch in ja["characters"].items():
        element = ELEMENT.get(ch.get("elementType"))
        if not element:
            continue  # 旅人(空/蛍)・無元素キャラは下で元素別に追加
        entry = {
            "key": key,
            "name": ch["name"],
            "element": element,
            "weapon": WEAPON.get(ch.get("weaponType"), ""),
            "rarity": ch.get("rarity"),
            "region": ch.get("region") or "",
            "version": char_ver.get(key, ""),
            "icon": char_icon(key),
        }
        if key in NAME_READINGS:
            entry["kana"] = NAME_READINGS[key]
        entry.update(talent_info(ja["talents"].get(key)))
        entry["ascension"] = ascension_info(ch)
        entry["costs"] = {"a": level_costs(ch.get("costs"), ASC_KEYS),
                          "t": level_costs((ja["talents"].get(key) or {}).get("costs"), TAL_KEYS)}
        characters.append(entry)

    traveler = ja["characters"].get("aether") or ja["characters"].get("lumine")
    if traveler:
        for tkey, element in TRAVELER_ELEMENT.items():
            tal = ja["talents"].get(tkey)
            if not tal:
                continue
            entry = {
                "key": tkey,
                "name": f"旅人（{ELEMENT_JA[element]}）",
                "element": element,
                "weapon": "Sword",
                "rarity": 5,
                "region": "",
                "version": "",
                "icon": char_icon("aether") or char_icon("lumine"),
                "kana": "たびびと そら ほたる",
            }
            entry.update(talent_info(tal))
            entry["ascension"] = ascension_info(traveler)
            entry["costs"] = {"a": level_costs(traveler.get("costs"), ASC_KEYS),
                              "t": level_costs(tal.get("costs"), TAL_KEYS)}
            characters.append(entry)

    characters.sort(key=lambda c: (str(c["version"]) or "0", c["key"]))

    # ---- 武器（★3以上）→ 武器突破素材シリーズ・精鋭素材・敵素材 ----
    weapon_ver = versions.get("weapons", {})
    weapons = []
    for key, w in ja["weapons"].items():
        if (w.get("rarity") or 0) < 3:
            continue
        costs = w.get("costs") or {}
        items = collect(costs.values())
        sk = next((weapon_id2key[x["id"]] for x in items if x["id"] in weapon_id2key), None)
        if not sk:
            continue
        # 突破1段階目の並びは [モラ, 武器突破素材, 精鋭素材, 敵素材]。精鋭・敵素材は最低レア（系統の代表名）を使う
        first = [it for it in (costs.get("ascend1") or []) if it["id"] != 202 and it["id"] not in weapon_id2key]
        elite = reg(mats.get(first[0]["id"]) or stub(first[0])) if len(first) > 0 else None
        common = reg(mats.get(first[1]["id"]) or stub(first[1])) if len(first) > 1 else None
        stat = w.get("mainStatText") or ""
        weapons.append({
            "key": key,
            "name": w["name"],
            "rarity": w.get("rarity"),
            "weapon": WEAPON.get(w.get("weaponType"), ""),
            "series": sk,
            "elite": elite,
            "common": common,
            "substat": f"{stat} {w.get('baseStatText') or ''}".strip() if stat else "",
            "effect": w.get("effectName") or "",
            "version": weapon_ver.get(key, ""),
            "icon": (img_weapons.get(key) or {}).get("filename_icon"),
            "costs": {"a": level_costs(costs, ASC_KEYS)},
        })
    weapons.sort(key=lambda w: (-w["rarity"], w["key"]))

    # 素材の入手方法（素材名 → {s: 入手方法の一覧, d: 秘境名, w: 開放曜日}）。genshin-db の sources をそのまま使う
    def item_info():
        out = {}
        for name, it in sorted(used_items.items()):
            src = [x for x in (it.get("sources") or []) if "{0}" not in x and x != "採集ポイントへ"]
            info = {}
            if src:
                info["s"] = src
            if it.get("dropDomainName"):
                info["d"] = it["dropDomainName"]
                info["w"] = days_of(it)
            if it.get("typeText"):
                info["k"] = it["typeText"]
            if info:
                out[name] = info
        return out

    game_versions = [v for v in char_ver.values() if re.match(r"^\d+\.\d+$", str(v))]
    latest = max(game_versions, key=lambda v: tuple(map(int, v.split(".")))) if game_versions else ""

    return {
        "schema": 1,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {"name": "genshin-db", "version": source_version, "gameVersion": latest,
                   **({"supplement": supplement} if supplement else {})},
        "talentSeries": talent_series,
        "weaponSeries": weapon_series,
        "characters": characters,
        "weapons": weapons,
        "itemIcons": dict(sorted(item_icons.items())),
        "itemInfo": item_info(),
    }


def carry_over_supplement(prev, out):
    """前回 Project Amber で足したキャラ・武器が今回の取得で抜けたら（Amber の古いキャッシュ・一時的な不具合など）、
    genshin-db に入るまでは前回の内容を残す。名前で比べる（genshin-db に入ればそちらが出力にあるので残さない）。"""
    psup = (prev.get("source") or {}).get("supplement") or {}
    sup = out["source"].setdefault("supplement", {"name": "Project Amber", "characters": [], "weapons": []})
    kept = []
    for kind, names_key in (("characters", "characters"), ("weapons", "weapons")):
        have = {x["name"] for x in out[kind]}
        for name in psup.get(names_key) or []:
            if name in have:
                continue
            entry = next((x for x in prev.get(kind) or [] if x["name"] == name), None)
            if not entry:
                continue
            out[kind].append(entry)
            sup.setdefault(names_key, []).append(name)
            kept.append(name)
            # 使っている素材の画像名・入手方法も前回の分から補う
            for rows in (entry.get("costs") or {}).values():
                for row in rows:
                    for item, _ in row:
                        for k in ("itemIcons", "itemInfo"):
                            if item not in out[k] and item in (prev.get(k) or {}):
                                out[k][item] = prev[k][item]
    if not kept:
        return
    print(f"今回の取得で抜けたため前回の補完を残す: {kept}")
    out["characters"].sort(key=lambda c: (str(c["version"]) or "0", c["key"]))
    out["weapons"].sort(key=lambda w: (-w["rarity"], w["key"]))
    out["itemIcons"] = dict(sorted(out["itemIcons"].items()))
    out["itemInfo"] = dict(sorted(out["itemInfo"].items()))
    vs = [c["version"] for c in out["characters"] if re.match(r"^\d+\.\d+$", str(c["version"]))]
    if vs:
        out["source"]["gameVersion"] = max(vs, key=lambda v: tuple(map(int, v.split("."))))


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    src, dst = sys.argv[1], sys.argv[2]
    source_version = sys.argv[3] if len(sys.argv) > 3 else ""
    with open(src, encoding="utf-8") as f:
        raw = json.load(f)
    supplement = None
    sup_path = sys.argv[4] if len(sys.argv) > 4 else ""
    if sup_path:
        try:
            with open(sup_path, encoding="utf-8") as f:
                added = merge_supplement(raw, json.load(f))
            supplement = {"name": "Project Amber", **added}
            print(f"Project Amber で補足: {added}")
        except (FileNotFoundError, json.JSONDecodeError, KeyError) as e:
            print(f"補助データを使わずに生成します: {e!r}")
    out = build(raw, source_version, supplement)

    try:
        with open(dst, encoding="utf-8") as f:
            prev = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        prev = None
    if prev and sup_path:
        carry_over_supplement(prev, out)

    # 内容に変化がなければ generatedAt も更新しない（無駄なコミットを防ぐ）
    if prev and {**prev, "generatedAt": None} == {**out, "generatedAt": None}:
        print("no changes")
        return

    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"wrote {dst}: {len(out['characters'])} characters, "
          f"{len(out['talentSeries'])} talent series, {len(out['weaponSeries'])} weapon series, "
          f"{len(out['weapons'])} weapons (game {out['source']['gameVersion']})")


if __name__ == "__main__":
    main()
