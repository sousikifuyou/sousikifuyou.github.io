# 原神素材

このフォルダ（`tools/ios/iphone-genshin-materials/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：原神の「今日開いている」天賦本・武器突破素材の秘境と、それを使うキャラ・武器を表示。キャラ・武器の検索（読みのあいまい検索）、必要素材とレベル指定の計算、お気に入り、素材の入手方法、日付切替までの残り時間。スマホ／PC レイアウト
- **仕組み**
  - データ：`.github/workflows/update-genshin-data.yml` が1日1回（予定は 06:17 JST。GitHub の混雑で数時間前後する）、npm の [genshin-db](https://github.com/theBowja/genshin-db) 最新版から `scripts/build_genshin_data.py` で `genshin-data.json` を生成し、変更があればコミット（Actions タブの「原神素材データ自動更新」から手動実行も可）。genshin-db のコードは実行せず、データだけを使う
  - アプリ：`genshin-data.json` を読み込んで localStorage に保存。画像は Project Amber / Enka.Network から読み込み、設定により `sw.js` でキャッシュ
  - 起動時に更新を確認し、新しい版があれば読み込み直す
- **今の状態**（2026-12-09 時点）：R0.6.14、運用中。キャラの天賦本などをローカル JSON で手動上書きする機能あり
  - ホーム画面から開いたときのヘッダーのぼやけ対策（R0.6.10〜R0.6.13）
    - `black-translucent` のままだと、iOS がステータスバー下端あたりをぼかし、ヘッダーのタイトルがぼやけた
    - R0.6.11〜R0.6.12：ヘッダーの中身を `safe-area-inset-top + 36px`→`30px` まで下げて解消（実機で確認）。ただし余白が大きい
    - R0.6.13：`apple-mobile-web-app-status-bar-style` を `default` にし、余白を Safari と同じにしてみたが、実機でタイトルがぼやけた
    - R0.6.14（現在）：R0.6.12 の形（`black-translucent` ＋ ヘッダーの中身を `safe-area-inset-top + 30px`）に戻した
  - 残っている課題：更新の確認・更新履歴の形式が共通ルール（`versionHistory` の JSON、新しい版は知らせるだけで勝手に読み込み直さない）にまだそろっていない。テーマの切り替えも `data-theme` 方式ではない
