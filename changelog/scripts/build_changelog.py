#!/usr/bin/env python3
"""各ツールの HTML から版数と更新履歴を集めて changelog/changelog.json を作る。

.github/workflows/update-changelog.yml から実行する（手元でも `python3 changelog/scripts/build_changelog.py`）。

読み取れる更新履歴の書き方（ツールごとに違うので全部に対応する）
  1. <script type="application/json" id="versionHistory"> [{ "version", "date", "changes": [...] }, ...]
  2. JavaScript の配列 const CHANGELOG / HISTORY / VERSION_HISTORY = [...]
       ['R0.1.0', '2026-12-07', '内容']           （ベクトル検索：[版, 日付, 内容]）
       ['R0.5.2', '内容', '2026/12/10']           （関数電卓：[版, 内容, 日付]）
       {v, d, t} / {v, d, n:[...]} / {v, d, items:[...]}
  3. 更新履歴が無いツールは、<title> などの版数と、git でそのファイルが最後に変わった日だけを載せる

ツールを追加・移動したら下の TOOLS も書き直す。
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "changelog", "changelog.json")

# id, 表示名, 区分, HTML ファイル（リポジトリの直下から）
TOOLS = [
    ("html-editor", "HTML Code Editor", "PC", "tools/pc/html-editor/HTML Code Editor_R1.html"),
    ("multi-tool", "Multi Tool", "PC", "tools/pc/multi-tool/Multi Tool.html"),
    ("local-llm", "ローカルLLM", "PC", "tools/pc/local-llm-html/local-llm.html"),
    ("vector-search", "ベクトル検索", "PC", "tools/pc/html-vector-search/html-vector-search.html"),
    ("code-editor", "コードエディタ", "PC", "tools/pc/code-editor/code-editor.html"),
    ("minutes-editor", "議事録エディタ", "PC", "tools/pc/minutes-editor/minutes-editor.html"),
    ("vector-editor", "ベクターエディタ", "PC", "tools/pc/vector-editor/vector-editor.html"),
    ("fft", "FFT解析", "iPhone", "tools/ios/iphone-fft/iPhone FFT.html"),
    ("angle", "方位・水準器", "iPhone", "tools/ios/iphone-angle/iPhone角度.html"),
    ("genshin", "原神素材", "iPhone", "tools/ios/iphone-genshin-materials/iPhone Genshin.html"),
    ("calculator", "関数電卓", "iPhone", "tools/ios/iphone-calculator/iPhone関数電卓.html"),
    ("htmlopen", "HTMLオープン", "iPhone", "tools/ios/iphone-htmlopen/iPhone HTMLオープン.html"),
    ("free-games", "無料ゲーム", "iPhone", "tools/ios/iphone-free-games/iPhone無料ゲーム.html"),
    ("kokeniwa", "こけにわ", "ゲーム", "games/ios/iphone-kokeniwa/iPhoneこけにわ.html"),
    ("kanjietc", "漢字etcゲーム", "ゲーム", "games/ios/iphone-kanjietcgames/iPhone漢字etcゲーム.html"),
    ("ai-gakusyuu", "生成AI 学習ノート", "ゲーム", "games/ios/iphone-ai-gakusyuu/iPhone生成AI学習.html"),
    ("python-gakusyuu", "Python 学習ノート", "ゲーム", "games/ios/iphone-python-gakusyuu/iPhonePython学習.html"),
    ("iyashi", "いやしの小箱", "ゲーム", "games/ios/iphone-iyashi/iPhone癒し.html"),
]

VERSION_RE = re.compile(r"R\d+(?:\.\d+)+")
DATE_RE = re.compile(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$")


# ---------- JavaScript の配列・オブジェクトの literal を読む（eval はしない） ----------
class JSParser:
    def __init__(self, s, i):
        self.s, self.i = s, i

    def ws(self):
        s = self.s
        while self.i < len(s):
            c = s[self.i]
            if c in " \t\r\n":
                self.i += 1
            elif s.startswith("//", self.i):
                j = s.find("\n", self.i)
                self.i = len(s) if j < 0 else j + 1
            elif s.startswith("/*", self.i):
                j = s.find("*/", self.i + 2)
                if j < 0:
                    raise ValueError("コメントが閉じていない")
                self.i = j + 2
            else:
                break

    def value(self):
        self.ws()
        c = self.s[self.i]
        if c == "[":
            return self.array()
        if c == "{":
            return self.obj()
        if c in "'\"`":
            return self.string()
        m = re.compile(r"-?\d+(?:\.\d+)?").match(self.s, self.i)
        if m:
            self.i = m.end()
            return float(m.group()) if "." in m.group() else int(m.group())
        m = re.compile(r"true|false|null").match(self.s, self.i)
        if m:
            self.i = m.end()
            return {"true": True, "false": False, "null": None}[m.group()]
        raise ValueError(f"読めない値（位置 {self.i}）: {self.s[self.i:self.i + 30]!r}")

    def string(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        esc = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}
        while True:
            c = self.s[self.i]
            if c == "\\":
                n = self.s[self.i + 1]
                if n == "u":
                    if self.s[self.i + 2] == "{":
                        j = self.s.index("}", self.i)
                        out.append(chr(int(self.s[self.i + 3:j], 16)))
                        self.i = j + 1
                    else:
                        out.append(chr(int(self.s[self.i + 2:self.i + 6], 16)))
                        self.i += 6
                    continue
                if n == "x":
                    out.append(chr(int(self.s[self.i + 2:self.i + 4], 16)))
                    self.i += 4
                    continue
                if n == "\n":
                    self.i += 2
                    continue
                out.append(esc.get(n, n))
                self.i += 2
                continue
            if q == "`" and self.s.startswith("${", self.i):
                raise ValueError("テンプレート文字列の ${} には対応していない")
            self.i += 1
            if c == q:
                return "".join(out)
            out.append(c)

    def array(self):
        self.i += 1
        out = []
        while True:
            self.ws()
            if self.s[self.i] == "]":
                self.i += 1
                return out
            out.append(self.value())
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1

    def obj(self):
        self.i += 1
        out = {}
        while True:
            self.ws()
            if self.s[self.i] == "}":
                self.i += 1
                return out
            if self.s[self.i] in "'\"":
                key = self.string()
            else:
                m = re.compile(r"[A-Za-z_$][\w$]*").match(self.s, self.i)
                if not m:
                    raise ValueError(f"読めないキー（位置 {self.i}）")
                key = m.group()
                self.i = m.end()
            self.ws()
            if self.s[self.i] != ":":
                raise ValueError(f"':' が無い（位置 {self.i}）")
            self.i += 1
            out[key] = self.value()
            self.ws()
            if self.s[self.i] == ",":
                self.i += 1


# ---------- 1件を { version, date, changes } にそろえる ----------
def norm_date(s):
    if not isinstance(s, str):
        return None
    m = DATE_RE.match(s.strip())
    if not m:
        return None
    return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"


def as_list(x):
    if x is None:
        return []
    if isinstance(x, list):
        return [str(v) for v in x if str(v).strip()]
    return [str(x)] if str(x).strip() else []


def norm_entry(e):
    if isinstance(e, dict):
        ver = e.get("version") or e.get("v")
        date = e.get("date") or e.get("d")
        changes = None
        for k in ("changes", "items", "n", "t", "text", "notes"):
            if k in e:
                changes = e[k]
                break
        return {"version": ver, "date": norm_date(date), "changes": as_list(changes)}
    if isinstance(e, list) and e:
        ver = e[0]
        rest = e[1:]
        date = None
        texts = []
        for r in rest:
            d = norm_date(r) if isinstance(r, str) else None
            if d and date is None:
                date = d
            else:
                texts.extend(as_list(r))
        return {"version": ver, "date": date, "changes": texts}
    return None


def from_json_block(html):
    m = re.search(r'<script[^>]*id="versionHistory"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return None
    return json.loads(m.group(1))


def from_js_array(html):
    for name in ("VERSION_HISTORY", "CHANGELOG", "HISTORY"):
        for m in re.finditer(r"\b(?:const|let|var)\s+" + name + r"\s*=\s*\[", html):
            try:
                return JSParser(html, m.end() - 1).value()
            except (ValueError, IndexError) as err:
                print(f"  {name} を読めなかった: {err}", file=sys.stderr)
    return None


def current_version(html):
    m = re.search(r"<title>([^<]*)</title>", html)
    if m:
        v = VERSION_RE.search(m.group(1))
        if v:
            return v.group()
    m = re.search(r"\b(?:APP_VERSION|VERSION|VER)\s*=\s*['\"](R[\d.]+)['\"]", html)
    return m.group(1) if m else None


def git_last_date(path):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cI", "--", path],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    if not out:
        return None
    # 日本時間の日付にする
    dt = datetime.fromisoformat(out).astimezone(timezone.utc)
    jst = dt.timestamp() + 9 * 3600
    return datetime.fromtimestamp(jst, timezone.utc).strftime("%Y-%m-%d")


def collect(tool_id, name, group, rel):
    path = os.path.join(ROOT, rel)
    with open(path, encoding="utf-8") as f:
        html = f.read()
    raw = from_json_block(html)
    source = "versionHistory"
    if raw is None:
        raw = from_js_array(html)
        source = "script"
    entries = []
    if isinstance(raw, list):
        for e in raw:
            n = norm_entry(e)
            if n and n["version"]:
                n["version"] = str(n["version"]).strip()
                entries.append(n)
    else:
        source = "none"
    cur = current_version(html) or (entries[0]["version"] if entries else None)
    last = git_last_date(rel)
    tool = {
        "id": tool_id,
        "name": name,
        "group": group,
        "url": "../" + rel,
        "version": cur,
        "lastModified": last,
        "historySource": source,
        "entries": entries,
    }
    if not entries:
        # 更新履歴を持っていないツール：最後にファイルが変わった日だけ載せる
        tool["entries"] = [{"version": cur, "date": last, "changes": [], "noHistory": True}]
    return tool


def main():
    tools = []
    for t in TOOLS:
        print(f"{t[1]} …", file=sys.stderr)
        tool = collect(*t)
        print(f"  {tool['version']}（{tool['historySource']}、{len(tool['entries'])} 件）", file=sys.stderr)
        tools.append(tool)

    data = {"schema": 1, "generatedAt": None, "tools": tools}

    # 中身が変わらなければ書き換えない（generatedAt だけのコミットを避ける）
    old = None
    if os.path.exists(OUT):
        try:
            with open(OUT, encoding="utf-8") as f:
                old = json.load(f)
        except ValueError:
            old = None
    if old and {**old, "generatedAt": None} == data:
        print("変更なし", file=sys.stderr)
        return
    data["generatedAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"書き出し: {os.path.relpath(OUT, ROOT)}", file=sys.stderr)


if __name__ == "__main__":
    main()
