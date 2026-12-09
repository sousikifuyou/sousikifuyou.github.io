# HTMLオープン

このフォルダ（`tools/ios/iphone-htmlopen/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：iPhone の「ファイル」アプリにある HTML（または ZIP にしたフォルダ）を開いて表示する。最近開いたファイルの履歴
- **仕組み**：読み込んだ HTML は sandbox の `iframe` で隔離して表示（このサイトのデータに触れられない）。ZIP は `DecompressionStream` で展開し、`src`・`href`・CSS の `url()`・`fetch` などを ZIP 内のファイルにつなぎ替え。履歴は IndexedDB。文字コード（UTF-8 / Shift_JIS / EUC-JP）を自動判定
- **今の状態**（2026-12-10 時点）：R0.1.2。未対応：ES Modules の相対 `import`、`location.href` でのページ移動、Web Worker、パスワード付き ZIP。R0.1.1 でホーム画面アプリの上端のぼやけ対策をルートの CLAUDE.md の共通ルール（`status-bar-style: default`、ステータスバーのすぐ下から描画）にそろえた（`black` → `default`）。R0.1.2 で html 要素に背景色を指定（ホーム画面アプリで上部がぼやけたため。確認中）
