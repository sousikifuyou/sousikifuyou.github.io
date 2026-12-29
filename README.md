# sousikifuyou.github.io

・自分用、勉強用です
・GitHubPagesに慣れるためのもの

公開ページ：https://sousikifuyou.github.io/ （`index.html` が各ソフトへのリンク集）

ツールの更新履歴：https://sousikifuyou.github.io/changelog/ （各ツールの版数と変更点を新しい順に一覧。GitHub Actions が自動で集める）

開発用の説明は `CLAUDE.md`（共通ルール・一覧）と、各ソフトのフォルダの `CLAUDE.md`（何をするか・仕組み・今の状態）にあります。

## ソフト一覧

| ソフト | 場所 | 何をするか |
|---|---|---|
| HTML Code Editor | `tools/pc/html-editor/` | HTML を書きながらプレビューするエディタ（CodeMirror） |
| Multi Tool | `tools/pc/multi-tool/` | 3D 建機・油圧機器（ポンプ・モータ・バルブ）のしくみの模型・油圧シリンダ推力・エンジン音周波数・FFT（iPhone 対応） |
| ローカルLLM | `tools/pc/local-llm-html/` | ブラウザ内で動く LLM チャット（WebLLM／Chrome 内蔵AI） |
| ベクトル検索 | `tools/pc/html-vector-search/` | ローカル資料フォルダを意味で検索（multilingual-e5、IndexedDB に保存） |
| コードエディタ | `tools/pc/code-editor/` | VS Code 風のコードエディタ（CodeMirror 6、ブラウザ内かパソコンのフォルダに保存、HTML・Markdown のプレビュー、Python の実行とターミナル） |
| 議事録エディタ | `tools/pc/minutes-editor/` | 議事録作成エージェントが書き出した議事録 HTML を見たまま編集して保存（目次が増えない、外部ライブラリなし） |
| ベクターエディタ | `tools/pc/vector-editor/` | ベクター描画（メニュー・コントロール・道具のグループ・パネルのドック。ペン・図形・文字・アンカー編集・パスファインダー・クリッピングマスク・画像トレース・定規とガイド・整列・レイヤー・複数のアートボード、SVG で保存、PNG 書き出し。iPhone・iPad はタッチ向けの画面） |
| FFT解析 | `tools/ios/iphone-fft/` | マイク・音声ファイルの FFT 解析 |
| 方位・水準器 | `tools/ios/iphone-angle/` | 方位・傾きを小数点以下まで表示、CSV 記録 |
| 原神素材 | `tools/ios/iphone-genshin-materials/` | 今日の天賦本・武器素材とキャラ・武器（データは毎日自動更新） |
| 関数電卓 | `tools/ios/iphone-calculator/` | カシオ風の関数電卓 |
| HTMLオープン | `tools/ios/iphone-htmlopen/` | HTML / ZIP を開いて表示、HTML を圧縮して短い data URL に変換（PC・iPad 横向きでは iPad・iPhone・PC の大きさでプレビュー） |
| 無料ゲーム | `tools/ios/iphone-free-games/` | Epic・Steam で今無料のゲームと残り時間（データは12時間ごとに自動更新） |
| こけにわ | `games/ios/iphone-kokeniwa/` | 一筆書きパズル（全30面） |
| 漢字etcゲーム | `games/ios/iphone-kanjietcgames/` | 文字遊び（もじMRI） |
| 生成AI 学習ノート | `games/ios/iphone-ai-gakusyuu/` | 生成AIのしくみ・ナレッジ活用・プロンプトの作り方を模擬体験で学ぶ教材 |
| Python 学習ノート | `games/ios/iphone-python-gakusyuu/` | Python をその場で実行しながら学ぶ教材（入門・応用・練習問題、課題の自動の答え合わせ） |
| いやしの小箱 | `games/ios/iphone-iyashi/` | 癒し系の内容を集めたアプリ（1つの HTML に足していく）。第1弾は 3D のスノードーム（雪の森・桜と神社・海の中・冬の街、振る・なぞる・ボタンで舞う、お休みモード）、第2弾は焚き火（森と川辺、薪をくべる・火の粉・夕暮れと夜）、第3弾は雨の窓辺（部屋・車・電車・船の窓を伝う雨粒とにじむ明かり、くもりを指で拭く、遠くの雷）、第4弾は夏の縁側（昼のセミ・夕方のヒグラシ・夜の虫、風で鳴る風鈴、扇風機、蚊取り線香とホタル）、第5弾は波打ち際（寄せては返す波と濡れた砂、昼・夕方・夜、波の強さ）、第6弾は雪見の露天風呂（岩風呂の湯気の向こうに雪の庭と山、触れると広がる波紋、降る雪と枝から落ちる雪、小川からたまに落ちてくるアヒルの玩具）。絵を出さず、音楽と環境音を選んで重ねる「音だけ」もある |

## フォルダ構成

各ソフトのフォルダには、そのソフトの説明を書いた `CLAUDE.md` があります（下の図では省略）。

```
.
├── index.html                  トップページ（各ツール・ゲームへのリンク）
├── README.md                   リポジトリの紹介（人向け）
├── CLAUDE.md                   Claude Code 向け：共通ルールとソフト一覧
├── changelog/                  ツールの更新履歴ページ（各ツールの版数と変更点を新しい順に一覧）
│   ├── index.html              ページ本体（changelog.json を読んで表示）
│   ├── changelog.json          自動生成データ（.github/workflows/update-changelog.yml が main への push ごとに更新）
│   └── scripts/                集計スクリプト（各ツールの HTML の更新履歴を読み取る）
├── tools/
│   ├── pc/                     PC 向けツール
│   │   ├── html-editor/        HTML コードエディタ
│   │   │   └── lib/            CodeMirror ライブラリ
│   │   ├── multi-tool/         自分用マルチツール（HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│   │   ├── local-llm-html/     ブラウザ内で動くローカルLLMチャット（local-llm.html 単体、使い方・ライブラリも内蔵）
│   │   ├── html-vector-search/ ローカル資料のベクトル検索（HTML 単体にライブラリを内蔵 + build.py + lib/）
│   │   ├── code-editor/        VS Code 風のコードエディタ（HTML 単体に CodeMirror を内蔵 + build.py + lib/、Python の実行環境 lib/pyodide/）
│   │   ├── minutes-editor/     議事録 HTML の編集エディタ（HTML 単体）
│   │   └── vector-editor/      ベクター描画エディタ（HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js。パスファインダーの計算ライブラリを埋め込み、元のファイルとライセンスは lib/）
│   └── ios/                    iPhone 向けツール
│       ├── iphone-fft/         FFT解析
│       ├── iphone-angle/       方位・水準器
│       ├── iphone-calculator/  関数電卓（カシオ風操作、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│       ├── iphone-htmlopen/    HTMLオープン（HTML / ZIP を読み込んで sandbox 内で表示、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
│       ├── iphone-free-games/  無料ゲーム（Epic・Steam の無料配布の一覧、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js + QRコード用ライブラリ lib/）
│       │   ├── free-games.json         自動生成データ（12時間ごとに更新、過去の配布の履歴も入る）
│       │   └── scripts/                データ取得スクリプト（.github/workflows/update-free-games.yml から実行）
│       └── iphone-genshin-materials/  原神素材
│           ├── genshin-data.json       自動生成データ（毎日更新）
│           ├── sw.js                   アイコン画像のキャッシュ（サービスワーカー）
│           ├── icon.svg / apple-touch-icon.png  アプリのアイコン（ホーム画面用）
│           └── scripts/                データ生成スクリプト
└── games/
    └── ios/                    iPhone 向けゲーム
        ├── iphone-kokeniwa/    こけにわ（一筆書きパズル、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
        ├── iphone-kanjietcgames/  漢字etcゲーム（もじMRI ほか、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
        ├── iphone-ai-gakusyuu/   生成AI 学習ノート（生成AIのしくみ・ナレッジ活用・プロンプトを模擬体験で学ぶ、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js + QRコード用ライブラリ lib/）
        ├── iphone-python-gakusyuu/  Python 学習ノート（Python を書いて実行しながら学ぶ、HTML 本体 + Python を動かす py-worker.js + ホーム画面用アイコン + オフライン用 sw.js + lib/（Python 本体の Pyodide・QRコード用ライブラリ））
        └── iphone-iyashi/      いやしの小箱（癒し系の内容を1つの HTML に集める。スノードーム・焚き火・雨の窓辺・夏の縁側・波打ち際・雪見の露天風呂、HTML 単体 + ホーム画面用アイコン + オフライン用 sw.js）
```

## 著作権

© 2026 sousikifuyou

音源・画像・ライブラリ・ゲームの素材など、第三者のものは除きます（それぞれの権利者・ライセンスに従います）。素材とライセンスは、各ソフトのバージョン情報や `lib/` のライセンスのファイルに書いています。
