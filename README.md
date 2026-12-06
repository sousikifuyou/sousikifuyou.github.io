# sousikifuyou.github.io

・自分用、勉強用です
・GitHubPagesに慣れるためのもの

## フォルダ構成

```
.
├── index.html                  トップページ（各ツール・ゲームへのリンク）
├── README.md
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
│       ├── iphone-tuner/       チューナー（チューナー＋メトロノーム、iphone-tuner.html 単体 + ホーム画面用アイコン + オフライン用 sw.js）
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

## 原神素材データの自動更新

`.github/workflows/update-genshin-data.yml` が毎日 06:17 (JST) に実行され、
npm で公開されている [genshin-db](https://github.com/theBowja/genshin-db) の最新版から
`tools/ios/iphone-genshin-materials/genshin-data.json` を生成し、変更があればコミットします。
Actions タブの「原神素材データ自動更新」から手動実行もできます。
