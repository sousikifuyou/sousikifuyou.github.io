# 無料ゲーム

このフォルダ（`tools/ios/iphone-free-games/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：Epic Games Store と Steam で「期間限定で無料（受け取ればずっと遊べる）」になっているゲーム・DLC を一覧で表示する iPhone 向けアプリ。無料期間の残り時間（あと〇日〇時間、1日未満は赤）と終了日時、Epic の近日無料（来週分・ミステリーゲーム）、過去の配布の履歴、受け取り済みの印（この端末の localStorage）。ストア別の絞り込み、DLC の表示切り替え、カード表示／リスト表示（小さいサムネイルで多く並べる）の切り替え。カードを右スワイプで「受け取った」、左スワイプで「見送る」（見送ったものは一覧から消え、「見送ったもの」の欄から戻せる）。受け取り済みにしたものは「今無料」から「過去の配布」の一番上に移る（✓ と残り時間つき）。前に開いたあとに増えたものに「NEW」。Steam の評価とゲームの概要（日本語）の表示（設定でオン・オフ）。過去の配布の名前検索。リスト表示・近日無料・見送ったもの・過去の配布の項目をタップすると下からカードが開く（概要の全文・ストアのページ・受け取った・見送る）。引き継ぎ（受け取り済み・見送り・設定を QR コード・引き継ぎコード・JSON ファイルで別の端末へ）
  - 受け取り（Claim）はできない。各ストアのページを開いて自分で受け取る（ログインが必要、自動操作は利用規約で禁止されていることが多い）
- **仕組み**
  - データ：`.github/workflows/update-free-games.yml` が12時間ごと（10:23 / 22:23 JST）と、Epic の入れ替え直後（金曜 01:11 JST）に `scripts/build_free_games.py` を実行し、`free-games.json` を作って変更があれば main にコミット（Actions タブの「無料ゲームデータ自動更新」から手動実行も可）。ブラウザから各ストアへは CORS で直接取れないため、この形にしている
    - Epic：`store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions?locale=ja&country=JP`。`promotionalOffers` の `discountPercentage == 0` が今無料、`upcomingPromotionalOffers` が近日無料。開始・終了日時あり。無料期間中は定価が 0 になっているため、定価は出ない
    - Steam：ストア検索（`search/results/?maxprice=free&specials=1&category1=998`（ゲーム）と `21`（DLC））で 100% オフの候補を拾い、`api.steampowered.com/IStoreBrowseService/GetItems`（キー不要）で `is_free_to_keep`・終了日時 `free_to_keep_ends`・定価・画像を取る。終了日時が無いときはストアのページの `InitDailyDealTimer` から読む
    - 評価：Steam の GetItems の `reviews.summary_filtered`（`review_score` 1〜9、`percent_positive`、`review_count`）を `review: { score, percent, count, source:"steam", appid }` に入れる。表示の言葉（非常に好評など）はアプリ側で score から決める
    - Epic のゲームは、Steam の `api/storesearch`（名前で検索。エディション名を外した名前でも探す）で同じ名前のゲームを見つけたら、その評価と `steamUrl` を付け、Epic の説明に日本語が無ければ Steam の日本語の概要に置き換える（ミステリーゲームは探さない）。評価の件数が変わるたびにデータも変わるので、ほぼ毎回コミットされる
    - あるストアの取得に失敗したら、そのストアは前回のデータ（まだ終わっていないもの）を残し、`sources.<store>.ok=false` と `error` を記録する（アプリに「取得に失敗（〇時点のデータ）」と出る）
    - 中身（`updatedAt`・`lastSuccess` を除く）が変わらなければファイルを書き換えない（無駄なコミットを避けるため）
  - `free-games.json` の形：`{ schema, updatedAt, sources:{epic,steam}, current:[…], upcoming:[…], history:[…] }`。1件は `{ id, store, kind(game|dlc|bundle), title, url, image, originalPrice, seller, description, start, end }`（日時は UTC の ISO 形式、Steam は `start` が null）
    - `history`：これまでに無料になったもの（今無料のものも含む）を新しい順に最大400件。`firstSeen`（初めて見つけた日時）、`ended`（終わった）、`endApprox`（終了日時が分からず、一覧から消えた時刻を終了とした）
  - アプリ：HTML 1ファイル＋ホーム画面用アイコン（`apple-touch-icon.png`。元の絵は `icon.svg`：紫の背景にゲームパッドの入ったギフト箱。Playwright で 180×180 の PNG にした）＋`sw.js`（ネットワーク優先、HTML・アイコン・JSON をキャッシュ。ゲームの画像はキャッシュしない）。`free-games.json` を読み、localStorage にも保存（読めないときは前回のデータを表示）。開始・終了の判定は端末の時計で行うので、取得が遅れても終わったものは出さず、近日無料は開始時刻になると「今無料」に移る。残り時間は30秒ごとに書き換え。アプリに戻ったとき、10分以上たっていればデータを読み直す
  - 自動取得の最終実行：原神素材と同じく GitHub の公開 API（`api.github.com/.../actions/workflows/update-free-games.yml/runs?per_page=1`、ログイン不要・1時間60回まで）から最新の実行の日時と結果を読み、一覧の上の状態の行と設定の「データについて」に出す（sessionStorage に10分キャッシュ。↻ ボタンでは取り直す）。次の予定はワークフローの cron と同じ時刻をアプリ側で計算して出す（cron を変えたら `nextRun()` も直す）
  - NEW の印：localStorage `freegames.seen`（id → 初めて見た時刻）に無いものが新しく出たら NEW。アプリを開いたとき・10分以上離れて戻ったときに印を付け直す（初めて開いたときは全部を見たことにして NEW を付けない）
  - 引き継ぎ：コードは `FREEGAMES1.` ＋ id の一覧と設定の JSON を deflate-raw（CompressionStream）して base64url（無いブラウザは `FREEGAMES0.` で圧縮なし）。QR コードは `ページの URL#/i/コード`（レベル L。印が多すぎて入らないときはコードかファイルを使うよう表示）。JSON ファイルは `{ app:"freegames", format:1, version, exportedAt, settings, data:{ claimed, skipped } }`。取り込むと印は合わせ（受け取り済みが優先）、設定は「設定も読み込む」にチェックしたときだけ上書き。`lib/` は生成AI 学習ノートと同じ qrcode.js と jsQR
  - ファイルとして開いたとき（`file://`）は公開ページの `free-games.json` を読む（GitHub Pages は CORS を許可している）
  - 共通ルールどおり：`versionHistory`・更新の確認（知らせるだけ）・ライト／ダークのテーマ（設定画面）・上端は不透明な sticky ヘッダー（全画面表示のとき上の余白 4px）
- **今の状態**（2026-12-31 時点）：R1.0.2（壊れた引き継ぎのリンク・QR コードでも案内を出す。`build_free_games.py` は Epic の空の結果を失敗として扱い、前回の配布中のゲームを残す。`sw.js` は、サーバーがエラーを返したときも保存済みのページを出す）。前の版 R1.0.1（「更新を確認」の通信に `?check=…` を付け、`sw.js` はこれをキャッシュで代わりにしない（オフラインで「最新版です」と出るのを防ぐ））。R1.0.0（完成版）
  - R1.0.0：ユーザーの希望で、R0.4.0 の内容を完成版とした（機能の変更なし）。これからの変更は不具合の修正や細かい改善なら R1.0.x、機能の追加なら R1.x.0
  - R0.4.0：受け取り済みは常に「今無料」から外し、「過去の配布」の一番上に出す（`renderHistory` で、無料期間中の受け取り済みを `_got` 付きで先頭に足す）。設定の「受け取り済みを隠す」はなくした（`hideClaimed` は引き継ぎの形を変えないため、設定の書き出し・読み込みにだけ残している）。右スワイプ・カードの「受け取った」ボタンのどちらでもカードが消え、「元に戻す」で取り消せる
  - R0.3.5：「見送ったもの」の行（`.skipped-row`）にも `data-open` を付け、タップで下からカードを開くようにした（「戻す」ボタンはそのまま）
  - R0.3.4：自動取得の最終実行（日時・成功／失敗／実行中）と次の予定を表示。GitHub の予定実行は数時間遅れることがある（2026-12-14 は 10:23 JST の予定が 13:28 JST に実行された）
  - R0.3.3：ホーム画面のアイコンを変更（4案からユーザーが選んだ「ギフト箱＋ゲームパッド」を、今までの紫の色で）
  - R0.3.2：リスト表示の「受け取った」ボタンをなくした（ユーザーの希望）。受け取り済みはカードを薄くし「✓ 受け取り済み」（`.got-mark`）を出す。印はスワイプか、タップで開くカードから付ける
  - R0.3.1：設定画面の一番上に「更新の確認」、「引き継ぎ」は `<details class="sec fold">` で折りたたみ（初めは閉じている）。下から開くカード（`.sheet-back`／`.sheet`）は開くときに作り、閉じたら消す（閉じている fixed の重ねを残さない）。下にスワイプ・背景のタップ・×・Esc で閉じる。カード表示のカードは今までどおりタップでストアを開く。概要を全文出せるよう、スクリプトの概要の文字数の上限を 200→1000 にした
  - R0.3.0：NEW の印、Steam の評価・概要（Epic のゲームも Steam で探して表示）、過去の配布の検索、引き継ぎ（QR コード・コード・JSON ファイル、設定も含む）。作業用ブランチで Actions を動かし、Steam の評価と、Skull and Bones（Epic）→ Steam の評価・日本語の概要が取れることを確認済み
  - R0.2.0：スワイプを追加。`.swipe`（背景に「✓ 受け取った」「見送る ✕」）の中のカード（リスト表示も同じ）を Pointer Events で横にドラッグし、幅の30%（最大120px）を超えるか速くはじくと実行。縦のスクロールは `touch-action:pan-y` で残す。右スワイプは「受け取り済みを隠す」がオフならカードを戻して印だけ付ける。直後は画面下のお知らせの「元に戻す」で取り消せる（5秒）。見送りは localStorage `freegames.skipped`（id → 日時）。近日無料の行は左スワイプ（見送る）だけ。設定に「見送りをすべて戻す」。初回だけスワイプの案内を表示（`freegames.swipeHintSeen`）
  - R0.1.1：リスト表示を追加（`body.view-list` のクラスで同じカードの見た目を CSS で切り替え。絞り込みの右のボタンで切り替え、localStorage `freegames.view` に保存）。データの自動取得を6時間ごとから12時間ごとに変更（ユーザーの希望。Steam のセール開始後の毎日の取得もやめた）
  - R0.1.0：最初の版。作業用ブランチで Actions を動かし、Epic・Steam とも取得できることを確認済み（Epic：今無料 1・近日 1、Steam：DLC 4、終了日時もすべて取得）
  - 残っている課題：iPhone 実機での表示（上端のぼやけを含む）は未確認。Steam の検索結果のページの作りが変わると取得できなくなる（そのときは Actions のログと `sources.steam.error` を見る）。12時間ごとなので、Steam の新しい無料配布は表示まで最大12時間ほど遅れる
  - 次にやるかもしれないこと：新しい無料ゲームが出たときの通知、Epic の定価を別の API から取る
