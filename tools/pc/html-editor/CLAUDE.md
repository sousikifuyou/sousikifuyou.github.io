# HTML Code Editor

このフォルダ（`tools/pc/html-editor/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：PC のブラウザで HTML を書きながら、横でプレビューを確認するエディタ。ファイルの読込・上書き保存、.txt / .html での保存、コピー・貼り付け
- **仕組み**：エディタ部分は CodeMirror 5（HTML・CSS・JavaScript の色分け、括弧・タグの自動補完、検索、折りたたみ、テーマ dracula）。プレビューは `iframe`（`sandbox="allow-scripts"`）に、入力が止まって 0.25 秒後に `srcdoc` で作り直して表示（`updatePreview`）。**`allow-same-origin` は付けない**（プレビュー中のスクリプトが、同じサイトのほかのツールの保存データを読めてしまうため）。枠の先頭に `previewHelper` を差し込み、localStorage・sessionStorage の代わり、スクロール位置の保持、「#見出し」リンクの移動を行う。中身は親の `previewState` が預かり、別のファイルを開く・貼り付け・クリアで消す。ファイルの読み書きは File System Access API（`showOpenFilePicker` など）
  - `HTML Code Editor_R1(外部ﾗｲﾌﾞﾗﾘ版).html`：CodeMirror を cdnjs から読み込む
  - `HTML Code Editor_R1.html`：同じ物を `lib/` から読み込む版
- **今の状態**（2026-12-31 時点）：lib 版 R1.06.07.03、外部ライブラリ版 R1.06.06.03。機能の追加は止めていて、不具合の修正だけ行う。プレビューは本体から隔離（.02）。開いたファイルの文字コード（Shift_JIS・EUC-JP・UTF-16・BOM 付き）を覚え、同じ文字コードで保存する（`decodeFile`・`encodeFile`・`currentEnc`）。保存していない変更は `savedGen` で判定（.03）。2つの版は読み込み先以外は同じ中身なので、直すときは両方に入れる。以前からのメモ：外部ライブラリ版は動作する。lib 版は「ローカルでは動くが GitHub Pages ではうまく動かない」（フォルダ内 README のメモ。原因は未調査）ため、リンクから開くときは外部ライブラリ版を使う
  - 外部ライブラリ版の `integrity` は CodeMirror 5.65.16 のもの。版やファイルを変えたら値も作り直す（合わないと読み込まれない）
