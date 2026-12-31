# ローカルLLM

このフォルダ（`tools/pc/local-llm-html/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

## このソフトだけの決まり（リポジトリ共通のルールより優先）

- 変更の流れはほかのソフトと同じ（作業用ブランチ → PR → 弊害がなければそのまま main にマージ。ルートの `CLAUDE.md`「変更の流れ」）。以前は main に直接プッシュしていたが、2026-12-14 にやめた
- コミットメッセージは「ローカルLLMツール R0.x.x に更新」
- 版数を上げるときは、ファイル内の `<title>`・画面の版数・`versionHistory` の先頭への追記に加えて、`README.md` の見出しと、ルートの `index.html` のリンク 2 か所（単体版・フォルダ版）も直す

- **何をするか**：ブラウザの中だけで動く LLM チャット（Edge / Chrome 向け）。会話履歴、アシスタント設定、ファイル添付、ナレッジ（Excel・Word・PDF などをキーワード検索・意味検索（ベクトル）して回答に使う）、Web検索（Wikipedia など）、会話の自動要約、フロート表示
- **仕組み**：WebLLM（WebGPU）または Chrome 内蔵AI（Gemini Nano）で推論。モデルは初回に huggingface.co からダウンロードしてブラウザにキャッシュ。会話・ナレッジは IndexedDB に保存。PDF・Word・Excel の読み取りは pdf.js・mammoth・SheetJS。ナレッジの意味検索は Transformers.js（multilingual-e5-small、CPU）
  - **編集するのは `folder/local-llm.html` だけ**。`python3 build.py` でライブラリを埋め込んだ単体版 `local-llm.html`（約 11MB）を作り直す
  - `index.html` は旧 URL からの移動用ページ
- **今の状態**（2026-12-31 時点）：R0.13.1（mammoth を 1.13.1 に更新。「自動の更新確認をオフにして保存」を追加。`<meta name="auto-update-check">` が `off` の HTML は `AUTO_UPD` が false になり、開いた時の確認をしない）、活発に開発中。詳しい使い方・開発メモ・版数のルール・今後のフェーズ（Ollama 対応など）はフォルダ内の `README.md` を参照
