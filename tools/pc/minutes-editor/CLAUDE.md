# 議事録エディタ

このフォルダ（`tools/pc/minutes-editor/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：Teams のトランスクリプトから議事録作成エージェント（LLM）が書き出した議事録 HTML を、見たままの画面で直して保存する（会社の Windows PC で、インストールなしの単独 HTML として Edge／Chrome で使う想定）
- **対象の議事録 HTML の形**：左に固定の目次（`ul#toc.toc-list`。ページ内スクリプトが DOMContentLoaded で h2・h3 から作り、見出しに `id="heading-N"`、IntersectionObserver で `.active`）、右にカード（`section.card`）。H2 は 会議概要／会議のサマリ／決定事項（`div.decision-box`）／ToDo（関連議題・ToDo・担当者・期日の表）／保留事項／議事内容／その他の注記／次回会議。議事内容の下に H3 で各議題、その下に「報告内容」「議論内容」「結論」の入れ子リスト。Font Awesome 6.4.0（CDN）。末尾に「議事録のドラフトを作成しました…人間が最終チェック…」の段落
- **仕組み**：`minutes-editor.html` 1ファイル、外部ライブラリなし
  - 編集画面は `iframe`（`sandbox="allow-same-origin"`、スクリプト不可）に `srcdoc` で入れ、`body.contentEditable`。**ページ内のスクリプトは動かさない**：読み込み時に `<script>` を取り出して `st.scripts` に元の文字のまま持ち、保存時に head／body の末尾へ戻す
  - 以前のエディタ（`05_HTML live エディタ_R0.11.html`）は designMode の iframe で動かしたページの `outerHTML` を書き戻していたため、スクリプトが作った目次の li・見出し id・active が保存され、開くたびに目次が増えていた。その対策が上の作り
  - 読み込み時の整理（`parseAndClean`）：広告ブロッカー・拡張機能が差し込んだ `<script>` など（`INJECTED`：adguard・chrome-extension:// など）、焼き込まれた `#toc` の中身、見出しの `heading-N` の id、`contenteditable` などの属性、中身のない li（`<li><br></li>`）を取り除き、内容は「整理」ボタンで表示
  - 目次は編集中だけ、見出しから作って `#toc` に表示（`data-me-gen` の印、押すとその見出しへ移動）。保存時（`serialize`）は `#toc` を空にし、`#me-style`・`data-me-*`・`contenteditable`・空の li を除き、body・head の末尾の空白を改行1つにそろえる（読み書きを繰り返しても内容が変わらないことを確認済み）
  - 元に戻す／やり直しは自前（`body.innerHTML` のスナップショット、300 回）。Ctrl+Z／Y とブラウザのメニューの取り消しもこれを使う
  - 書式は `execCommand`（styleWithCSS）。表の行・列の追加削除は DOM を直接操作。Tab はリストで字下げ（入れ子）、表で次のセル
  - 貼り付けは初期設定で文字だけ（設定で切替、localStorage の `minutesEditor.v1.plainPaste`）
  - ファイルは File System Access API（読込・上書保存・名前を付けて保存。名前の初期値は `<title>`）。使えないブラウザは input と ダウンロード。ドラッグ＆ドロップで開ける
  - ソース表示（textarea）：境界線をドラッグして幅を変更（`minutesEditor.v1.srcW`）。ソースを直すと 0.7 秒後に左の編集画面を作り直す
  - 確認プレビュー：保存される HTML を `sandbox="allow-scripts"` の iframe で、ページ内スクリプトを動かして表示
  - 「新規」は、ファイル内の `<textarea id="tpl">` のひな形（上の形の議事録）から作る
  - 保存していない編集内容は localStorage の `minutesEditor.v1.draft` に一時保存し、次に開いたときに「復元する」を出す
  - テーマ（ライト／ダーク、`minutesEditor.v1.theme`）はエディタの部分だけ。議事録の画面は議事録の色のまま
  - 「更新を確認」：タイトル「議事録エディタ」を押した全般の設定から。ルートの `CLAUDE.md` のとおり（`versionHistory`、ファイルとして開いたときは公開ページと比べて「新しい版をダウンロード」）
- **今の状態**（2026-12-13 時点）：R0.1.0（最初の版）。以前のエディタの機能のうち、読込・上書保存・名前を付けて保存・タイトルからファイル名・太字などの装飾・文字色／背景色・表の行列の追加削除・元に戻す／やり直し・Ctrl+S/Z/Y・境界線ドラッグを引き継いだ。会社の PC（file:// で開いたとき）での実機確認はまだ
  - 次に相談して決めたいこと：引き継ぐ機能の過不足、議事録向けの機能（ToDo の担当者・期日の空欄チェック、議題（H3＋報告内容／議論内容／結論）のひな形の挿入、発言者名の一括置換など）
