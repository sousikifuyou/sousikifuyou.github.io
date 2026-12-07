# sousikifuyou.github.io

・自分用、勉強用です
・GitHubPagesに慣れるためのもの

公開ページ：https://sousikifuyou.github.io/ （`index.html` が各ソフトへのリンク集）

> **新しい会話（Claude Code など）で開発を始めるときは、まずこの README を読んでください。**
> 下の「ソフトごとの説明」に、各ソフトが何をするか・仕組み・今の状態をまとめています。
> ソフトを更新したら、そのソフトの「今の状態」も合わせて書き直してください。

## 共通のつくり・開発ルール

- **サーバー側の処理はなし**。GitHub Pages で HTML をそのまま公開しています。ビルドが必要なのはローカルLLM（`build.py`）だけです
- **基本は HTML 1ファイル**（CSS・JavaScript も同じファイル内）。外部の CDN に頼らず、必要なライブラリは同じフォルダの `lib/` に置きます
- **データは端末のブラウザ内に保存**（localStorage / IndexedDB）。サーバーには送りません
- **版数**：`<title>` と画面に `R0.xx` などの版数を表示し、ファイル内の更新履歴（`CHANGELOG` / `HISTORY` / `versionHistory`）の先頭に追記します
- **iPhone 向けアプリの共通部品**
  - `apple-touch-icon.png`：ホーム画面に追加したときのアイコン
  - `sw.js`（サービスワーカー）：ネットワーク優先で最新版を取り、オフラインや通信が遅い時（4秒）はキャッシュから表示
  - 「更新を確認」：公開中の HTML を取り直し、中の版数と比べて新しければ読み込み直す
- **変更の流れ**：作業用ブランチで変更 → PR → main にマージ（main に直接入れない）
- **ソフトを追加・移動したら**：`index.html` のリンク、この README のフォルダ構成とソフトごとの説明を更新します（`index.html` のリンクは自動で別タブで開きます）
- フォルダ名は小文字とハイフン（`tools/pc/〇〇`、`tools/ios/iphone-〇〇`、`games/ios/iphone-〇〇`）

## フォルダ構成

```
.
├── index.html                  トップページ（各ツール・ゲームへのリンク）
├── README.md                   このファイル（各ソフトの説明・状態）
├── CLAUDE.md                   Claude Code 向けの作業メモ（README を読む・更新する）
├── tools/
│   ├── pc/                     PC 向けツール
│   │   ├── html-editor/        HTML コードエディタ
│   │   │   └── lib/            CodeMirror ライブラリ
│   │   ├── multi-tool/         自分用マルチツール（HTML 単体）
│   │   └── local-llm-html/     ブラウザ内で動くローカルLLMチャット（local-llm.html 単体、使い方・ライブラリも内蔵）
│   └── ios/                    iPhone 向けツール
│       ├── iphone-fft/         FFT解析
│       ├── iphone-angle/       方位・水準器
│       ├── iphone-calculator/  関数電卓（カシオ風操作、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│       ├── iphone-htmlopen/    HTMLオープン（HTML / ZIP を読み込んで sandbox 内で表示、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│       └── iphone-genshin-materials/  原神素材
│           ├── genshin-data.json       自動生成データ（毎日更新）
│           ├── sw.js                   アイコン画像のキャッシュ（サービスワーカー）
│           ├── icon.svg / apple-touch-icon.png  アプリのアイコン（ホーム画面用）
│           └── scripts/                データ生成スクリプト
└── games/
    └── ios/                    iPhone 向けゲーム
        ├── iphone-kokeniwa/    こけにわ（一筆書きパズル、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
        ├── iphone-kanjietcgames/  漢字etcゲーム（もじMRI ほか、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
        └── iphone-ai-gakusyuu/   生成AI 学習ノート（生成AIのしくみを模擬体験で学ぶ、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js + QRコード用ライブラリ lib/）
```

## ソフト一覧

2026-12-07 時点。

| ソフト | 場所 | 版 | 状態 |
|---|---|---|---|
| HTML Code Editor | `tools/pc/html-editor/` | R1.06.06.01 / R1.06.07.01 | 動作する（外部ライブラリ版）。更新は止まっている |
| Multi Tool | `tools/pc/multi-tool/` | R0.2 | 動作する。FFT は試作 |
| ローカルLLM | `tools/pc/local-llm-html/` | R0.10.31 | **開発中**（頻繁に更新） |
| FFT解析 | `tools/ios/iphone-fft/` | R0.21 | 動作する。しばらく更新なし |
| 方位・水準器 | `tools/ios/iphone-angle/` | R0.21 | 動作する。しばらく更新なし |
| 原神素材 | `tools/ios/iphone-genshin-materials/` | R0.69 | 運用中（データは毎日自動更新） |
| 関数電卓 | `tools/ios/iphone-calculator/` | R0.50 | 運用中（機能はほぼそろった） |
| HTMLオープン | `tools/ios/iphone-htmlopen/` | R0.1 | 最初の版 |
| こけにわ | `games/ios/iphone-kokeniwa/` | 版数表示なし | 遊べる（全30面） |
| 漢字etcゲーム | `games/ios/iphone-kanjietcgames/` | R0.9 | もじMRI のみ公開。ほかの遊びは準備中 |
| 生成AI 学習ノート | `games/ios/iphone-ai-gakusyuu/` | 0.5.8 | **開発中**（頻繁に更新） |

## ソフトごとの説明

### HTML Code Editor（`tools/pc/html-editor/`）
- **何をするか**：PC のブラウザで HTML を書きながら、横でプレビューを確認するエディタ。ファイルの読込・上書き保存、.txt / .html での保存、コピー・貼り付け
- **仕組み**：エディタ部分は CodeMirror 5（HTML・CSS・JavaScript の色分け、括弧・タグの自動補完、検索、折りたたみ、テーマ dracula）。プレビューは `iframe`（sandbox）に表示。ファイルの読み書きは File System Access API（`showOpenFilePicker` など）
  - `HTML Code Editor_R1(外部ﾗｲﾌﾞﾗﾘ版).html`：CodeMirror を cdnjs から読み込む
  - `HTML Code Editor_R1.html`：同じ物を `lib/` から読み込む版
- **今の状態**：外部ライブラリ版は動作する。lib 版は「ローカルでは動くが GitHub Pages ではうまく動かない」（フォルダ内 README のメモ。原因は未調査）ため、リンクから開くときは外部ライブラリ版を使う。本リポジトリに入ってからの機能更新はなし

### Multi Tool（`tools/pc/multi-tool/`）
- **何をするか**：仕事で使う計算・確認用の PC ツールをタブでまとめたもの
  - 油圧シリンダ推力（押し力・引き力、速度、必要圧力の逆算、圧力別の推力表）
  - エンジン音の周波数（回転1次・爆発一次と高調波、キャンベル線図、測定周波数→回転数、確認用の合成音）
  - FFT解析（音声・動画・CSV を読み込み、平均スペクトル・スペクトログラム・ピーク一覧）
  - 3D 建機（油圧ショベル／ホイールローダをキーボードで操作。寸法入力でモデル生成、正投影・線画表示、PNG 保存、設定の JSON 保存）
- **仕組み**：HTML 1ファイル、外部ライブラリなし。3D は自前の WebGL2 描画、音は Web Audio API。詳しくはフォルダ内の `README.md`
- **今の状態**：R0.2。FFT は試作段階。今後の予定（フォルダ内 README より）：特殊フロント・他機種、作業範囲図・寸法線、FFT のマイク入力・次数解析

### ローカルLLM（`tools/pc/local-llm-html/`）
- **何をするか**：ブラウザの中だけで動く LLM チャット（Edge / Chrome 向け）。会話履歴、アシスタント設定、ファイル添付、ナレッジ（Excel・Word・PDF などをキーワード検索して回答に使う）、Web検索（Wikipedia など）、会話の自動要約、フロート表示
- **仕組み**：WebLLM（WebGPU）または Chrome 内蔵AI（Gemini Nano）で推論。モデルは初回に huggingface.co からダウンロードしてブラウザにキャッシュ。会話・ナレッジは IndexedDB に保存。PDF・Word・Excel の読み取りは pdf.js・mammoth・SheetJS
  - **編集するのは `folder/local-llm.html` だけ**。`python3 build.py` でライブラリを埋め込んだ単体版 `local-llm.html`（約 6MB）を作り直す
  - `index.html` は旧 URL からの移動用ページ
- **今の状態**：R0.10.31、活発に開発中。詳しい使い方・開発メモ・版数のルール・今後のフェーズ（RAG・Ollama 対応など）はフォルダ内の `README.md` を参照

### FFT解析（`tools/ios/iphone-fft/`）
- **何をするか**：iPhone のマイクや音声・動画ファイルの音を FFT 解析して、波形・スペクトル・スペクトログラムを表示。ピーク一覧、CSV 出力、区間を指定した解析
- **仕組み**：HTML 1ファイル。マイクは `getUserMedia`（HTTPS が必要）、解析は Web Audio API、描画は canvas
- **今の状態**：R0.21。本リポジトリに入ってからの更新なし。ホーム画面用アイコン・`sw.js` はまだない

### 方位・水準器（`tools/ios/iphone-angle/`）
- **何をするか**：iPhone の方位・傾き（ピッチ・ロール）を小数点以下まで表示する水準器。ゼロ点設定で相対値、毎秒10回の記録と CSV 保存
- **仕組み**：HTML 1ファイル。DeviceOrientation / DeviceMotion（iOS は「動作と方向」の許可が必要）、計測中は Wake Lock で画面を消さない
- **今の状態**：R0.21。本リポジトリに入ってからの更新なし。ホーム画面用アイコン・`sw.js` はまだない

### 原神素材（`tools/ios/iphone-genshin-materials/`）
- **何をするか**：原神の「今日開いている」天賦本・武器突破素材の秘境と、それを使うキャラ・武器を表示。キャラ・武器の検索（読みのあいまい検索）、必要素材とレベル指定の計算、お気に入り、素材の入手方法、日付切替までの残り時間。スマホ／PC レイアウト
- **仕組み**
  - データ：`.github/workflows/update-genshin-data.yml` が毎日 06:17 (JST) に、npm の [genshin-db](https://github.com/theBowja/genshin-db) 最新版から `scripts/build_genshin_data.py` で `genshin-data.json` を生成し、変更があればコミット（Actions タブの「原神素材データ自動更新」から手動実行も可）。genshin-db のコードは実行せず、データだけを使う
  - アプリ：`genshin-data.json` を読み込んで localStorage に保存。画像は Project Amber / Enka.Network から読み込み、設定により `sw.js` でキャッシュ
  - 起動時に更新を確認し、新しい版があれば読み込み直す
- **今の状態**：R0.69、運用中。キャラの天賦本などをローカル JSON で手動上書きする機能あり

### 関数電卓（`tools/ios/iphone-calculator/`）
- **何をするか**：カシオの関数電卓風の操作感の電卓。COMP・STAT・TABLE・EQN・BASE-N・CMPLX・MATRIX・VECTOR モード、教科書どおりの表示（自然表示）、横長レイアウト、計算履歴、片手モード、長押し・上スワイプで SHIFT/ALPHA、取扱説明書、表示テーマ
- **仕組み**：HTML 1ファイル（約 230KB）＋ホーム画面用アイコン＋`sw.js`。PC では「フロート登録」（ブックマークレット）で、どのページの上にも電卓を浮かべられる（Document Picture-in-Picture を使用）
- **今の状態**：R0.50、運用中。機能はほぼそろい、最近は操作性・設定まわりの調整

### HTMLオープン（`tools/ios/iphone-htmlopen/`）
- **何をするか**：iPhone の「ファイル」アプリにある HTML（または ZIP にしたフォルダ）を開いて表示する。最近開いたファイルの履歴
- **仕組み**：読み込んだ HTML は sandbox の `iframe` で隔離して表示（このサイトのデータに触れられない）。ZIP は `DecompressionStream` で展開し、`src`・`href`・CSS の `url()`・`fetch` などを ZIP 内のファイルにつなぎ替え。履歴は IndexedDB。文字コード（UTF-8 / Shift_JIS / EUC-JP）を自動判定
- **今の状態**：R0.1（最初の版）。未対応：ES Modules の相対 `import`、`location.href` でのページ移動、Web Worker、パスワード付き ZIP

### こけにわ（`games/ios/iphone-kokeniwa/`）
- **何をするか**：一筆書きパズル。指でなぞって飛び石を並べ、苔のマスをすべて一度ずつ踏んで最後に茶室へ。池・岩・灯籠・松には入れない。特別なマス（必ず曲がる／まっすぐ進む など）あり。全30面、ヒント・もどす
- **仕組み**：HTML 1ファイル＋アイコン＋`sw.js`。ステージはプログラムで生成（面番号から決まる乱数で池・岩などを置き、深さ優先探索で一筆書きの道が見つかる配置だけを採用。同じ面は毎回同じ形）。効果音は Web Audio、進みぐあいは localStorage
- **今の状態**：遊べる状態。画面に版数・更新履歴の表示はない

### 漢字etcゲーム（`games/ios/iphone-kanjietcgames/`）
- **何をするか**：文字遊びのゲーム集。今は「もじMRI」（文字を上から輪切りにした断面を順に映し、元の言葉を当てる）のみ。おまかせ出題（343語、文字数指定可）、自分でお題を入れることもできる
- **仕組み**：HTML 1ファイル＋アイコン＋`sw.js`。文字を canvas に描いて断面を切り出す。画面の色（自動／ライト／ダーク）
- **今の状態**：R0.9。ほかの遊びは「準備中」。元ネタは QuizKnock の動画（非公式のファンメイドと明記）

### 生成AI 学習ノート（`games/ios/iphone-ai-gakusyuu/`）
- **何をするか**：生成AIのしくみを、アニメーションと模擬体験で基礎から学ぶ教材。基礎編・応用編・発展編・実践編（トークン、次のトークン予測、Temperature、Attention、ベクトル検索、画像生成、エージェント、評価と安全性、ファインチューニング、コスト、ローカルLLM など）と確認クイズ
- **仕組み**：HTML 1ファイル（約 290KB）＋アイコン＋`sw.js`。模擬体験は canvas で描画（実際の AI は使わない）。進捗は localStorage に保存し、引き継ぎコード／QR コードで別の端末へ移せる（`lib/` に qrcode.js と jsQR。読み取りはカメラ）
- **今の状態**：0.5.8、活発に開発中（内容の正確さ・模擬体験の調整が中心）
