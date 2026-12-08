# CLAUDE.md

自分用・勉強用のツールやゲームを GitHub Pages（https://sousikifuyou.github.io/）で公開しているリポジトリです。

**ソフトごとの説明（何をするか・仕組み・今の状態）は、各ソフトのフォルダの `CLAUDE.md` にあります。**
作業するソフトのフォルダの `CLAUDE.md` を最初に読んでください。

## 共通のつくり・開発ルール

- **サーバー側の処理はなし**。GitHub Pages で HTML をそのまま公開しています。ビルドが必要なのはローカルLLM（`folder/local-llm.html` を編集して `python3 build.py`）と、ベクトル検索のライブラリを差し替えたとき（`python3 build.py`）だけです
- **基本は HTML 1ファイル**（CSS・JavaScript も同じファイル内）。外部の CDN に頼らず、必要なライブラリは同じフォルダの `lib/` に置きます（HTML Editor の外部ライブラリ版だけは例外で cdnjs を使用）
- **データは端末のブラウザ内に保存**（localStorage / IndexedDB）。サーバーには送りません
- **版数**：`R(大).(中).(小)` の形（例：`R0.5.0`）。`<title>` と画面に表示し、ファイル内の更新履歴（`CHANGELOG` / `HISTORY` / `VERSION_HISTORY` / `versionHistory`）の先頭に追記します
  - 小（右）を上げる：不具合の修正、細々とした機能の追加・改善（例：R0.5.0 → R0.5.1）
  - 中（真ん中）を上げる：比較的大きな機能追加（例：R0.5.1 → R0.6.0）
  - 大（左）を上げる：メジャーアップデート（例：R0.6.0 → R1.0.0）
  - 中・小は 10 を超えても桁上がりしない（R0.9.0 の次の大きめの追加は R0.10.0）
  - 「更新を確認」で版数を比べるときは3つの数字で比べる。2026-12-07 より前の旧形式（`R0.50` など2つの数字）は `R0.5.0` と同じとして扱う
  - 例外：HTML Code Editor（`R1.06.06.01` など）は更新を止めているため旧形式のまま。こけにわは版数の表示がまだない
- **iPhone 向けアプリの共通部品**
  - `apple-touch-icon.png`：ホーム画面に追加したときのアイコン
  - `sw.js`（サービスワーカー）：ネットワーク優先で最新版を取り、オフラインや通信が遅い時（4秒）はキャッシュから表示
  - 「更新を確認」：公開中の HTML を取り直し、中の版数と比べて新しければ読み込み直す
- **変更の流れ**：作業用ブランチで変更 → PR → main にマージ（main に直接入れない）
  - **例外：ローカルLLM（`tools/pc/local-llm-html/`）だけは main に直接コミット・プッシュする**（PR は作らない）。詳しくはそのフォルダの `CLAUDE.md`
- **ソフトを更新したら**：ファイル内の版数・更新履歴に加えて、そのフォルダの `CLAUDE.md` の「今の状態」を書き直します
- **ソフトを追加・移動したら**：`index.html` のリンク、下の「ソフト一覧」、`README.md` のフォルダ構成・一覧を更新し、新しいフォルダには `CLAUDE.md`（何をするか・仕組み・今の状態）を作ります（`index.html` のリンクは自動で別タブで開きます）
- フォルダ名は小文字とハイフン（`tools/pc/〇〇`、`tools/ios/iphone-〇〇`、`games/ios/iphone-〇〇`）

## ソフト一覧

| ソフト | 場所 | 何をするか |
|---|---|---|
| HTML Code Editor | `tools/pc/html-editor/` | HTML を書きながらプレビューするエディタ（CodeMirror） |
| Multi Tool | `tools/pc/multi-tool/` | 3D 建機・油圧シリンダ推力・エンジン音周波数・FFT（iPhone 対応） |
| ローカルLLM | `tools/pc/local-llm-html/` | ブラウザ内で動く LLM チャット（WebLLM／Chrome 内蔵AI） |
| ベクトル検索 | `tools/pc/html-vector-search/` | ローカル資料フォルダを意味で検索（multilingual-e5、IndexedDB に保存） |
| FFT解析 | `tools/ios/iphone-fft/` | マイク・音声ファイルの FFT 解析 |
| 方位・水準器 | `tools/ios/iphone-angle/` | 方位・傾きを小数点以下まで表示、CSV 記録 |
| 原神素材 | `tools/ios/iphone-genshin-materials/` | 今日の天賦本・武器素材とキャラ・武器（データは毎日自動更新） |
| 関数電卓 | `tools/ios/iphone-calculator/` | カシオ風の関数電卓 |
| HTMLオープン | `tools/ios/iphone-htmlopen/` | iPhone 内の HTML / ZIP を開いて表示 |
| こけにわ | `games/ios/iphone-kokeniwa/` | 一筆書きパズル（全30面） |
| 漢字etcゲーム | `games/ios/iphone-kanjietcgames/` | 文字遊び（もじMRI） |
| 生成AI 学習ノート | `games/ios/iphone-ai-gakusyuu/` | 生成AIのしくみを模擬体験で学ぶ教材 |

## フォルダ構成

各ソフトのフォルダには、そのソフトの説明を書いた `CLAUDE.md` があります（下の図では省略）。

```
.
├── index.html                  トップページ（各ツール・ゲームへのリンク）
├── README.md                   リポジトリの紹介（人向け）
├── CLAUDE.md                   Claude Code 向け：共通ルールとソフト一覧
├── tools/
│   ├── pc/                     PC 向けツール
│   │   ├── html-editor/        HTML コードエディタ
│   │   │   └── lib/            CodeMirror ライブラリ
│   │   ├── multi-tool/         自分用マルチツール（HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│   │   ├── local-llm-html/     ブラウザ内で動くローカルLLMチャット（local-llm.html 単体、使い方・ライブラリも内蔵）
│   │   └── html-vector-search/ ローカル資料のベクトル検索（HTML 単体にライブラリを内蔵 + build.py + lib/）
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
