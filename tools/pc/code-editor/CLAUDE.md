# コードエディタ（code-editor）

このフォルダ（`tools/pc/code-editor/`）のソフトの説明です。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：パソコンのブラウザ（Edge / Chrome 向け、ほかのブラウザでもフォルダーを開く以外は動く）で動く、VS Code 風のコードエディタ。デザインはローカルLLMと同じグレー基調＋紫のアクセント
  - 画面：タイトルバー（メニュー・ファイル検索の箱）、アクティビティバー、サイドバー（エクスプローラー・検索）、タブ、パンくずリスト、エディター、プレビュー（右）、パネル（問題・コンソール、下）、ステータスバー
  - エディター：シンタックスハイライト（約30言語）、マルチカーソル（Ctrl+D・Alt+クリック・Ctrl+Alt+↑↓）、矩形選択（Shift+Alt+ドラッグ）、検索と置換（Ctrl+F / Ctrl+H）、折りたたみ、入力候補、括弧の自動閉じ、ミニマップ、インデントのガイド線、行の移動・複製、コメントの切り替え
  - ファイル：ブラウザ内のワークスペース（IndexedDB）か、パソコンのフォルダー（File System Access API、読み書き）。新規作成・名前の変更（F2）・削除・ドラッグで移動・外からのドロップで読み込み・ZIP の読み込みと書き出し・ワークスペースの外のファイルを開く（Ctrl+O）・無題のファイル
  - コマンドパレット（Ctrl+Shift+P）、ファイルに移動（Ctrl+P、あいまい検索）、行へ移動（Ctrl+G）、ワークスペース全体の検索と置換（Ctrl+Shift+F、大小区別・単語単位・正規表現・含める／除外するファイル）
  - プレビュー（Ctrl+Shift+V）：HTML・Markdown・SVG。入力に合わせて自動更新。HTML はワークスペース内の CSS・JS・画像を埋め込んで表示し、CSS・JS を書き換えても更新。HTML 内のリンクでワークスペースの別の HTML に移れる。別タブでも開ける
  - 実行（F5）：JavaScript ファイルを見えない枠の中で実行し、`console.log` などを「コンソール」に表示。コンソールからプレビュー内で JS を実行できる
  - 構文チェック：JavaScript・TypeScript・JSON・CSS・Python の書き間違いを波線と「問題」パネルに表示
  - 保存していない変更は自動で控え（IndexedDB の `backups`）を取り、再読み込みしても戻る。自動保存（オフ／1秒後／ほかに移ったとき）、保存時の行末空白の削除・最後の改行
  - 文字コード：UTF-8（BOM 付きはそのまま）・Shift_JIS・UTF-16 LE を読める。保存は UTF-8。改行コード（LF / CRLF）は判定して保ったまま保存、ステータスバーで切り替え
  - ライト／ダークテーマ（OS に合わせる・ライト・ダーク）、更新の確認（ローカルLLMと同じ動き）
  - Python（R0.2.0〜）：.py を F5 で実行し、下のパネルの「ターミナル」に結果を表示。input() での入力、エラーの行番号表示、ワークスペースのファイルの読み書き（作った・変えたファイルはワークスペースに保存）、matplotlib の図の表示。ターミナルは Python の対話モード（>>>）で、`python ファイル名`・`pip install`（ネットワークを許可したとき）・`ls`・`clear`・`help`。Shift+Enter で選んだコードをターミナルで実行。■ で止める（Worker ごと止めるので変数は消える）
  - Python フォルダ（R0.3.0〜）：設定 → Python でパソコンのフォルダを選ぶと、実行環境とパッケージをそこから読む（ブラウザの中には保存しない）。無いときは、ダウンロードしてそのフォルダの `pyodide-314.0.8` に保存（ブラウザの中の分は消す）。インターネットから読み込んだ Pyodide のパッケージも同じフォルダに、pip install で PyPI から入れた .whl は `wheels` に保存し、次からはそこから使う。実行環境の入ったフォルダ（前に保存したフォルダ・`lib/pyodide`・Pyodide の完全版を展開したフォルダ）を初めから選んでもよい。版が違う実行環境は使わない（`pyodide.mjs` に `"314.0.8"` があるかで判定）
  - ヘルプ（R0.3.0〜）：「VS Code との違い（できないこと）」の一覧（`#vsDiffDlg`）。設定の書き出し・読み込みはヘルプから「設定の保存」の画面を開く形にまとめた（コマンドパレットの「設定を JSON ファイルに書き出す」なども残っている）。ファイルのメニューに「設定を開く」
  - 設定の保存（R0.2.0〜）：設定を JSON ファイルに書き出す／読み込む／JSON としてエディターで開いて編集（保存で反映）。設定自動保存（ローカルLLMと同じ）：選んだフォルダの `code-editor-settings.json` に、変えるたびに約2秒後に保存。フォルダから復元。書き出しに画面の配置・検索の条件を含めるか選べる
- **仕組み**
  - エディター本体は CodeMirror 6。`lib/entry.js` から esbuild で `lib/codemirror.bundle.min.js`（`window.CM`）を作り、`build.py` が HTML の `<!-- LIBS:BEGIN -->`〜`<!-- LIBS:END -->` に埋め込む（約 1.2MB）。Markdown のプレビューは marked、ミニマップ・インデントのガイド線は @replit の拡張（すべて MIT、ライセンスは `lib/THIRD_PARTY_LICENSES.txt` と画面の「ライセンス」）
  - 1つの EditorView を使い回し、タブごとに EditorState（取り消しの履歴・選択・スクロール位置も）を持つ。設定は Compartment で切り替え、ほかのタブには切り替えたときに反映（`settingsGen`）
  - シンタックスハイライトの色は CSS 変数（`--syn-*`）。テーマの切り替えは CSS だけで変わる
  - 保存場所は `BrowserFS`（IndexedDB `code-editor` の `files`）と `FolderFS`（フォルダーのハンドルは `handles` に保存し、次に開いたとき許可を取り直す）。`node_modules`・`.git` などは開いたときだけ中身を読む
  - プレビューは `sandbox`（allow-same-origin なし）の iframe に `srcdoc` で入れる。画像は data URL にする。console などは postMessage でパネルに送る
  - 設定・画面の状態・開いていたタブは localStorage `codeEditor.v1`（`backup` は設定の保存の設定で、書き出しには入れない）。設定自動保存のフォルダのハンドルは IndexedDB の `handles` の `__settingsSave`
  - Python：Pyodide 314.0.8（Python 3.14）を `lib/pyodide/` に置く（HTML には埋め込まない。約 13MB）。最初に使うときに、Web で開いたときは同じ場所の `lib/pyodide/` から、ファイルから開いたとき（file://）は公開ページの `lib/pyodide/` からダウンロードし、IndexedDB の `runtime` に保存（次からはオフラインで動く）
  - Python は Worker（`#pyWorkerSrc`、準備の Python は `#pySetupSrc`）で動かす。file:// では Chrome が blob のモジュール Worker を許さないので、普通の Worker にし、.mjs の `export` を書き換えて importScripts で読み込む。Pyodide は普通の Worker を断るので、読み込む前に `importScripts` を隠している（Pyodide を上げるときは要確認）
  - input() は JSPI（`pyodide.ffi.run_sync`）で入力を待つ。実行のたびにワークスペースのファイルを Worker の `/home/pyodide/ws` に書き込み、実行後に変わったファイルを返してワークスペースに保存（編集中のファイルは上書きしない）
  - 足りないパッケージ（numpy など）は、Worker の fetch を横取りして本体の画面に頼み（`pkg` メッセージ）、本体が Python フォルダ → 設定でオンにしたときだけ cdn.jsdelivr.net（Pyodide の配布元）の順に探して渡す（初期はオフ）。Pyodide が sha256 を確かめる
  - Python フォルダ（`PyFolder`）：ハンドルは IndexedDB の `handles` の `__pyFolder`。読み書きの許可は、Python を起動するとき（F5 などの操作の直後）に求める。PyPI の .whl は Worker の fetch で見つけたら本体に送って `wheels` に保存し、pip install のときに名前が合う .whl を Worker に渡して `emfs:` から入れる
- **ファイル**
  - `code-editor.html`：本体。**編集するのは LIBS:BEGIN〜END 以外の部分だけ**
  - `build.py`：`lib/codemirror.bundle.min.js` とライセンス文を HTML に埋め込み直す（`python3 build.py`）
  - `lib/pyodide/`：Python の実行環境（npm の pyodide から変更せずにコピー。ライセンスは `lib/pyodide/LICENSE.txt`）。Pyodide を上げるときは、`npm install pyodide@版` → 5つのファイルをコピー → HTML の `PY_VERSION` を直す
  - `lib/entry.js`・`lib/package.json`：バンドルの元。ライブラリを足す・更新するときは `cd lib && npm install && npm run bundle` → `python3 ../build.py`（`lib/node_modules` はコミットしない）
- **今の状態**（2026-12-10 時点）：R0.3.0。Python フォルダ（実行環境・パッケージをパソコンのフォルダに置く）と、ヘルプの「VS Code との違い」を追加。Playwright（Chromium）で、ファイルの作成・名前の変更・削除・移動、保存と控えの復元、検索と置換、プレビュー、JS の実行とコンソール、ZIP の読み書き、フォルダーの読み書き（OPFS で代用）、構文チェック、Python の実行（Web・file://、input()、ファイルの書き戻し、エラー表示、対話モード、停止）、設定の書き出し・読み込み・JSON 編集・自動保存と復元、Python フォルダ（空のフォルダへの保存、実行環境の入ったフォルダを直接選ぶ、版の違うフォルダ、パッケージのフォルダへの保存とオフラインでの読み込み、wheels からの pip install、PyPI の .whl の保存。フォルダは OPFS、配布元・PyPI は模擬の応答で代用）を確認済み。本物の cdn.jsdelivr.net・PyPI からの読み込みは、作業環境から外部に接続できず未確認
  - 制限：Python はブラウザの中なので、OS のコマンド（シェル）は使えない。threading・subprocess・ソケット通信は使えない。止めると変数などは消える
  - 制限：プレビューは独立した環境で動くため、プレビュー内の JS から localStorage などは使えない。`<script type="module">` の `import` で別ファイルは読めない。整形（Shift+Alt+F）は JSON のみ本格的で、ほかの言語は字下げをそろえるだけ。Shift_JIS のファイルは保存すると UTF-8 になる
  - 次にやること（案）：エディターの左右分割、Prettier による整形、Git の差分表示、プレビュー内の localStorage の代わり
