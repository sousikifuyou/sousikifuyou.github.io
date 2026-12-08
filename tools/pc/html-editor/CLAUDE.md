# HTML Code Editor

このフォルダ（`tools/pc/html-editor/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：PC のブラウザで HTML を書きながら、横でプレビューを確認するエディタ。ファイルの読込・上書き保存、.txt / .html での保存、コピー・貼り付け
- **仕組み**：エディタ部分は CodeMirror 5（HTML・CSS・JavaScript の色分け、括弧・タグの自動補完、検索、折りたたみ、テーマ dracula）。プレビューは `iframe`（sandbox）に表示。ファイルの読み書きは File System Access API（`showOpenFilePicker` など）
  - `HTML Code Editor_R1(外部ﾗｲﾌﾞﾗﾘ版).html`：CodeMirror を cdnjs から読み込む
  - `HTML Code Editor_R1.html`：同じ物を `lib/` から読み込む版
- **今の状態**（2026-12-07 時点）：外部ライブラリ版は動作する。lib 版は「ローカルでは動くが GitHub Pages ではうまく動かない」（フォルダ内 README のメモ。原因は未調査）ため、リンクから開くときは外部ライブラリ版を使う。本リポジトリに入ってからの機能更新はなし
