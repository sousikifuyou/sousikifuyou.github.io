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
  - **ホーム画面アプリ（全画面表示）の上端のぼやけ対策**：iPhone 向けの HTML はすべてこの形にそろえる
    - `<meta name="apple-mobile-web-app-status-bar-style" content="default">` にする。ページはステータスバーのすぐ下から描画され、ステータスバーは `theme-color` で塗られる。`theme-color` はアプリの背景色（上部のヘッダーの色）にし、テーマを切り替えたら JS で書き換える
    - `black-translucent`（ステータスバーの裏までページを広げる）は使わない。iOS がステータスバー下端あたりをぼかして重ねるため、上部の文字がぼやける（原神素材 R0.6.10〜R0.6.12 で確認）。`black` も関数電卓で上端の約25pxがぼやけていたため使わない
    - **描画の開始位置はステータスバーのすぐ下に固定**し、上部の中身を下げる余白（`safe-area-inset-top + 30px` など）は入れない。全画面表示のときの一番上の要素（ヘッダーなど）の上の余白は 4px にする（原神素材 R0.6.14 で、ぼやけずに上まで寄せられることを確認）
    - 全画面表示かどうかは `<head>` で `navigator.standalone`（iOS では `display-mode` メディアクエリが効かないため JS で判定）を見て `<html>` に `standalone` クラスを付け、`html.standalone` のときだけ上の余白を 4px にする（Safari で開いたときは通常の余白）
    - 上部に固定・追従するヘッダーは不透明にする（半透明・すりガラスだとステータスバーとの境目で中身が透ける）
    - **ステータスバーの設定は、ホーム画面に追加した時点のものが使われ続ける**。`status-bar-style` を変えたら、ホーム画面のアイコンを削除して追加し直さないと反映されない（確認するときも必ず追加し直す）
  - `sw.js`（サービスワーカー）：ネットワーク優先で最新版を取り、オフラインや通信が遅い時（4秒）はキャッシュから表示
  - 「更新を確認」：下の「ソフトの更新の確認」のとおり
- **ソフトの更新の確認（「更新を確認」）**：ローカルLLM（`tools/pc/local-llm-html/`）の動きを基本とし、新しく作るソフト・手を入れるソフトはこれに合わせます（既存のソフトは、次に手を入れるときにそろえる）
  - 更新履歴は HTML の先頭近くに `<script type="application/json" id="versionHistory">` として置く。中身は新しい版を先頭にした配列 `[{ "version": "R0.3.2", "date": "2026-12-08", "changes": ["変更点1", "変更点2"] }, …]`。画面の版数と `<title>` もこの先頭の版にそろえる
  - 「更新を確認」は公開中の HTML（GitHub Pages）を取得し、`versionHistory` の先頭の版と今の版を3つの数字で比べる（大きいファイルは `versionHistory` まで読んだら通信を打ち切ってよい）
  - 新しい版があれば、**今の版より新しい版の `changes` をすべて「更新内容」として表示**し（ローカルLLMと同じく、結果のメッセージの下にグレーの小さい文字で「版（日付）」の見出しと箇条書き）、「更新する」を押すと読み込み直して切り替える（`sw.js` がある場合はネットワーク優先なので最新版が入る）
  - 最新版なら「最新版です（公開中のバージョン：〇〇）」、確認できなければ理由と「今の版のまま使える」ことを表示する
  - 開いた時（iPhone 向けはアプリに戻った時も）に自動で確認してよいが、**新しい版があることを知らせるだけで、勝手に読み込み直さない**（入力中・操作中の内容を失わないため）
  - バージョン情報の画面で、`versionHistory` の全部を更新履歴として表示し、使用中の版がわかるようにする
  - ファイルとして開いているとき（`file://`）は、公開ページの版と比べて確認と履歴の表示だけ行う。読み込み直しても新しくならないので、「更新する」の代わりに「新しい版をダウンロード」で公開中の HTML を保存してもらう
  - 版数の読み取り方を変えるときは、すでに配布した古い版が新しい版を見つけられるよう、古い版が読んでいた書き方（例：`const VERSION='R0.3.2'`）も新しい版に残す
- **テーマ（ライト／ダーク）**：新しく作るソフト・手を入れるソフトは、ライトテーマとダークテーマを用意します（既存のソフトは、次に手を入れるときにそろえる）
  - 初期は **OS の設定に合わせる**（`prefers-color-scheme`）。設定で「OS の設定に合わせる／ライト／ダーク」を選べ、選んだテーマはブラウザに保存して次回も使う
  - 「OS の設定に合わせる」のときは、OS 側の切り替えにもその場で追従する
  - 色は CSS 変数にまとめ、`<html data-theme="light|dark">` で切り替える。表示前（`<head>` 内）にテーマを決めて、読み込み時に白く光らないようにする。`color-scheme` も合わせて、入力欄やスクロールバーもテーマに合わせる
  - canvas に描くグラフや SVG の図も、CSS 変数から色を読んでテーマに合わせる。ただし PNG 保存など書き出す画像の色は、テーマではなくソフト内の設定（背景色など）に従う
  - 設定の置き場所は、そのソフトの全般の設定（設定画面）。更新の確認もそこからできるようにする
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
