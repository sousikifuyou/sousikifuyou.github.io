# HTMLオープン

このフォルダ（`tools/ios/iphone-htmlopen/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：iPhone の「ファイル」アプリにある HTML（または ZIP にしたフォルダ）を開いて表示する。最近開いたファイルの履歴。HTML を gzip 圧縮して、開くと自動で展開する短い data URL（`tracer_url.txt`）や圧縮版 HTML に変換する（data URL 変換）
- **仕組み**：読み込んだ HTML は sandbox の `iframe` で隔離して表示（このサイトのデータに触れられない）。ZIP は `DecompressionStream` で展開し、`src`・`href`・CSS の `url()`・`fetch` などを ZIP 内のファイルにつなぎ替え。履歴は IndexedDB。文字コード（UTF-8 / Shift_JIS / EUC-JP）を自動判定
- **data URL 変換の仕組み**：UTF-8 かを `TextDecoder` の `fatal:true` で確認 → `CompressionStream("gzip")` → base64url（32768 バイトずつ文字列にして `btoa`、`+`→`-`・`/`→`_`・末尾の `=` を削る）→ 展開用 HTML（`EXP_HEAD` ＋データ＋`EXP_TAIL`。即時実行の async 関数で `DecompressionStream("gzip")` → `document.open/write/close`）。data URL は `"data:text/html;charset=utf-8," + encodeURIComponent(前半) + データ + encodeURIComponent(後半)`（全体を base64 にしない）。画面は「使う端末」（iPhone / iPad / PC：使い方とおすすめの出力形式が変わる。iPad・PC の広い画面は2列）と「出力形式」（data URL の txt／圧縮版 HTML）を選べる。保存（UTF-8・BOM なし）・共有・コピー（txt のみ）・このアプリで確認（圧縮版をビューアで開く）。変換元は「ファイル」アプリか履歴の HTML
- **今の状態**（2026-12-22 時点）：R0.2.0。R0.2.0 で data URL 変換、ライト／ダークのテーマ（`htmlopen.theme`）、更新を確認・更新履歴（`versionHistory`）を追加し、viewport に `maximum-scale=1` を入れた。未対応：ES Modules の相対 `import`、`location.href` でのページ移動、Web Worker、パスワード付き ZIP。引き継ぎ（書き出し・読み込み）はまだ無い（保存しているのは開いたファイルそのものの履歴と少しの設定で、QR コードやコードでは運べないため見送り）。iPhone 実機での data URL 変換（保存・共有・コピー）の確認はまだ。ぼやけ対策：ホームと data URL 変換の見出しは不透明な sticky、ビューアは absolute・上部バーは sticky（2026-12-10 に縦向きの実機で確認済み）
