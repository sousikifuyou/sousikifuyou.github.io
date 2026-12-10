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
- **仕組み**
  - エディター本体は CodeMirror 6。`lib/entry.js` から esbuild で `lib/codemirror.bundle.min.js`（`window.CM`）を作り、`build.py` が HTML の `<!-- LIBS:BEGIN -->`〜`<!-- LIBS:END -->` に埋め込む（約 1.2MB）。Markdown のプレビューは marked、ミニマップ・インデントのガイド線は @replit の拡張（すべて MIT、ライセンスは `lib/THIRD_PARTY_LICENSES.txt` と画面の「ライセンス」）
  - 1つの EditorView を使い回し、タブごとに EditorState（取り消しの履歴・選択・スクロール位置も）を持つ。設定は Compartment で切り替え、ほかのタブには切り替えたときに反映（`settingsGen`）
  - シンタックスハイライトの色は CSS 変数（`--syn-*`）。テーマの切り替えは CSS だけで変わる
  - 保存場所は `BrowserFS`（IndexedDB `code-editor` の `files`）と `FolderFS`（フォルダーのハンドルは `handles` に保存し、次に開いたとき許可を取り直す）。`node_modules`・`.git` などは開いたときだけ中身を読む
  - プレビューは `sandbox`（allow-same-origin なし）の iframe に `srcdoc` で入れる。画像は data URL にする。console などは postMessage でパネルに送る
  - 設定・画面の状態・開いていたタブは localStorage `codeEditor.v1`
- **ファイル**
  - `code-editor.html`：本体。**編集するのは LIBS:BEGIN〜END 以外の部分だけ**
  - `build.py`：`lib/codemirror.bundle.min.js` とライセンス文を HTML に埋め込み直す（`python3 build.py`）
  - `lib/entry.js`・`lib/package.json`：バンドルの元。ライブラリを足す・更新するときは `cd lib && npm install && npm run bundle` → `python3 ../build.py`（`lib/node_modules` はコミットしない）
- **今の状態**（2026-12-10 時点）：R0.1.0、最初の版。Playwright（Chromium）で、ファイルの作成・名前の変更・削除・移動、保存と控えの復元、検索と置換、プレビュー、JS の実行とコンソール、ZIP の読み書き、フォルダーの読み書き（OPFS で代用）、構文チェックを確認済み
  - 制限：プレビューは独立した環境で動くため、プレビュー内の JS から localStorage などは使えない。`<script type="module">` の `import` で別ファイルは読めない。整形（Shift+Alt+F）は JSON のみ本格的で、ほかの言語は字下げをそろえるだけ。Shift_JIS のファイルは保存すると UTF-8 になる
  - 次にやること（案）：エディターの左右分割、Prettier による整形、Git の差分表示、プレビュー内の localStorage の代わり
