# ベクトル検索（html-vector-search）

このフォルダ（`tools/pc/html-vector-search/`）のソフトの説明です。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：パソコンの Chrome で、ローカルの資料フォルダ（.txt / .md / .pdf / .csv / .xlsx、サブフォルダも）を読み込み、意味の近さで検索する。質問に近い順に5件を、点数と出典（ファイル名・シート名・行番号／ページ／行）付きで表示する。型番・番号向けに普通の文字検索も併用
- **仕組み**
  - 分割：文章（.txt / .md / .pdf）は段落を基本に 300〜500 字、前の件の最後の文（〜100字）を次の件の頭に重ねる。PDF は行の間隔から段落を推定（pdf.js）
  - 表（.csv / .xlsx）は1行1件で「見出し:値、見出し:値」。空のセルは省く。500 字を超える行は「見出し:値」の単位で分け、2件目から先頭の項目を頭に付ける。.xlsx は SheetJS（公式配布 0.20.3）で全シートを読み、結合セルは範囲内の全セルに値を補う。.csv は UTF-8 / Shift_JIS を自動判定
  - 見出し行は自動推定（幅の半分以上が埋まり、ほとんどが数字でない短い文字で重複のない最初の行。タイトル行は飛ばす）。画面でファイル・シートごとに直せる（IndexedDB の meta `headers` に保存）
  - 数値化：Transformers.js 4.3.2 で `Xenova/multilingual-e5-small`（q8 = onnx/model_quantized.onnx、mean pooling・正規化あり）。資料に `passage: `、質問に `query: ` を付ける。モデルは初回に huggingface.co から取得してブラウザにキャッシュ。onnxruntime-web は CPU 版の WASM（WebGPU なし）を同梱
  - Web から開いたときは Worker で数値化。file:// で開いたときは Chrome が blob の module Worker を許さないので画面側で動かす（`Embedder`）
  - 保存：IndexedDB `html-vector-search`。`files`（パス・サイズ・更新日時・見出し行の設定）、`chunks`（文章・ベクトル・ファイル名・更新日時・シート・行番号・ページなど）、`meta`（前回のフォルダのハンドル・見出しの手直し）
  - 差分更新：サイズと更新日時（と見出し行の設定、`SCHEMA` 定数）を比べ、変わったファイルだけ数値化。消えたファイルのデータは削除。途中で中止したファイルは次回やり直し
  - 検索：全件のベクトルとの内積（＝コサイン類似度）＋ 文字の一致（質問中の型番らしい英数字・漢字カタカナの語。ハイフンや空白を除いても比べる）× 0.25。モードは「意味＋文字」「意味だけ」「文字だけ」
  - `window.VectorSearch.search(質問, { k, mode })` が結果（点数・出典の情報・本文）を返す。次の段階（回答を作るAI）はこれを使う
- **ファイル**
  - `html-vector-search.html`：本体。ライブラリは末尾の `<!-- LIBS:BEGIN -->`〜`<!-- LIBS:END -->` に gzip＋base64 で内蔵（約 7.6MB）。**編集するのはその上の部分だけ**
  - `build.py`：`lib/` の中身を HTML の末尾に埋め込み直す（`python3 build.py`）。ライブラリを差し替えたときに実行
  - `lib/`：transformers（transformers.min.js・ort-wasm-simd-threaded.mjs/.wasm）、pdfjs（cmaps 含む）、sheetjs。各ライセンスも
- **今の状態**（2026-12-31 時点）：R0.1.1（同じ名前の別フォルダは `confirmFolder()` が `isSameEntry` かファイルの重なりで見分けて確認する。強調表示は元の文字で探してから無害化）。検索結果の表示まで完成。Chrome（Web から・file:// から）で読み込み〜数値化〜検索を確認済み
  - 次にやること：回答を作るAI（ローカルLLM など）を足す
  - 課題：スキャン画像の PDF は読めない（OCR なし）。大きな表は数値化に時間がかかる（約 5〜8 件/秒）。WebGPU は未対応
