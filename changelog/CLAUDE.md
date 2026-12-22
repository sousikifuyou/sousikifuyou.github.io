# ツールの更新履歴ページ

このフォルダ（`changelog/`）の説明です。**手を入れたら、下の「今の状態」も書き直してください**。

- **何をするか**：サイト上のツール・ゲームの版数と変更点を集め、どのツールがいつ更新されたかを新しい順に一覧する1ページ（https://sousikifuyou.github.io/changelog/）。トップページ（`index.html`）からリンク
- **仕組み**
  - `scripts/build_changelog.py`：`TOOLS` に並べた各ソフトの HTML を読み、更新履歴を `{ version, date, changes[] }` にそろえて `changelog.json` に書き出す。中身が変わらなければファイルを書き換えない（`generatedAt` だけのコミットを避ける）
    - 読み取る書き方：`<script type="application/json" id="versionHistory">`（共通ルールの形）を最優先。無ければ JavaScript の `const VERSION_HISTORY / CHANGELOG / HISTORY = [...]` を自前の簡単な読み取り（eval しない）で読む。`[版, 日付, 内容]`・`[版, 内容, 日付]`・`{v,d,t}`・`{v,d,n:[]}`・`{v,d,items:[]}` に対応。日付の `2026/12/10` は `2026-12-10` に直す
    - 更新履歴の無いソフト（HTML Code Editor・FFT解析・方位・水準器・こけにわ）は、`<title>` などの版数と、git でそのファイルが最後に変わった日（日本時間）を1件だけ載せる（`noHistory: true`）
    - **更新履歴の無いソフトを Claude Code で書き換えるときは、そのソフトに `versionHistory`（共通ルールの「ソフトの更新の確認」の形）を足す**（ルートの `CLAUDE.md` にも同じルール）。最初の1件はその回の版と変更点でよい。足したらスクリプトが自動でそちらを読むので、`TOOLS` の書き換えは要らない。上の一覧からこのソフトを外す
    - ソフトを追加・移動したら `TOOLS`（id・表示名・区分 PC/iPhone/ゲーム・HTML のパス）を書き直す
  - `.github/workflows/update-changelog.yml`：main への push（`*.html`・スクリプト・ワークフローが変わったとき）、毎日 03:37 JST、手動実行で動き、`changelog.json` が変わればコミット（`fetch-depth: 0` で git の履歴をすべて取る）。毎回最新の main に合わせてから集計し、push が断られたら最新を取り直して集計からやり直す（続けてマージしたとき、前の集計のコミットと `changelog.json` がぶつかって失敗したため。2026-12-22）
  - `changelog.json` の形：`{ schema:1, generatedAt, tools:[{ id, name, group, url, version, lastModified, historySource(versionHistory|script|none), entries:[{ version, date, changes[], noHistory? }] }] }`
  - `index.html`：`changelog.json` を読んで表示。上に「ツールごとの最新版」（最終更新の新しい順、行を押すとそのツールだけに絞る）、下に日付ごとの一覧（同じ日のなかはツールごとにまとめる）。区分・ツールでの絞り込み、変更点の検索、30件ずつ表示して「もっと見る」。テーマは OS に合わせる／ライト／ダーク（localStorage `siteChangelog.theme`）。サイトのページなので版数は付けていない
    - 版の色：R1 以降（大きい数字が 1 以上。旧形式の HTML Code Editor R1.06.07.01 も含む）は一旦完成した版として緑＋「✓」（`.ver.done`）、R0 は開発中として黄色。表の下に凡例
- **今の状態**（2026-12-20 時点）：版の色で完成（R1 以降）と開発中（R0）を分けた。最初の版では15 ソフト・計 220 件を集計できることを手元で確認済み
  - 残っている課題：更新履歴の無いソフトは、版数に関係ない一括の修正でも「最終更新日」が変わる
