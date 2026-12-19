# ベクターエディタ

このフォルダ（`tools/pc/vector-editor/`）のソフトの説明です。Claude Code はこのフォルダのファイルを開くと、この内容を自動で読み込みます。
**このソフトを更新したら、下の「今の状態」も書き直してください**（版数・日付・残っている課題・次にやること）。

- **何をするか**：Illustrator のようなベクター描画エディタ。PC の Edge／Chrome で、インストールなしの単独 HTML として使う（最終的には iPhone 向けの画面も作りたい）
- **仕組み**：`vector-editor.html` 1ファイル。ライブラリはパスファインダー用の polygon-clipping 0.15.7（MIT）だけで、HTML の中の `<script id="lib-polygon-clipping">` に埋め込んである（元のファイルは `lib/polygon-clipping.umd.min.js`、ライセンスは `lib/LICENSES.txt`。差し替えるときは、その script の中身を lib/ のファイルで置き換える。ビルドは無し）
  - **データ**（`doc`）：`{ w, h, bg（'#rrggbb' か null＝透明）, objs, next }`。オブジェクトは `id`・`type`・`name`・`m`（SVG の matrix の6つの数）・`hidden`・`locked`・`op`（不透明度）と、葉のものは塗り `fill {k:none|solid|lin|rad, c, c2, a（線形の角度）}`・線 `stroke {k:none|solid, c}`・`sw`・`dash`・`cap`・`join`
    - 種類：`rect {x,y,w,h,rx}`・`ellipse {cx,cy,rx,ry}`・`path {subs:[{nodes:[{x,y,ix,iy,ox,oy,s}],closed}], rule}`（ix/iy＝入るハンドル、ox/oy＝出るハンドル、s＝スムーズ）・`text {x,y,text（改行あり）,size,font,bold,italic,anchor,lh}`・`image {x,y,w,h,href（data: URL）}`・`group {children}`
    - **変形の持ち方**（`applyD`→`normalize`）：パスは変形を点に焼き込み `m` は常に単位行列。長方形・楕円は拡大縮小を寸法に焼き込み `m` は回転と移動だけ（斜めにゆがむとパスに変える）。文字・画像は `m` に持つ。グループは `m` を持たず、変形は中の葉にかける。線の幅は初期設定では拡大縮小で変えない（設定 `scaleStroke` で変える）
  - **描画**：`render()` が `doc` から SVG の文字を作り `#content` に入れ直す（`svgOf`、`data-id` 付き）。塗りのない形には当たり判定用の見えない太い線（`data-hit`、`vector-effect:non-scaling-stroke`）を重ね、文字は `pointer-events="bounding-box"`。大きさは `getBBox`（`lbox`／`wboxOf`）。表示は `#world` の translate＋scale（`view {x,y,z}`）、選択枠・アンカー・ガイドは画面座標の `#uiG`、選んだものの輪郭は `#hlG`
  - **選択**：選択ツールは一番上の階層の id（`sel`）、ダイレクト選択は葉の id → 選んだアンカー（`"サブパス:番号"`）の `dsel`。枠（`frameObjs`）は1つならそのオブジェクトの向き（回転した枠）、複数なら全体の外枠。拡大縮小・回転・反転は枠の座標で作った変形を `F.m・D・F.m⁻¹` でかける
  - **操作**（pointer events、ドラッグは `drag.kind`）：move（Shift で水平・垂直、Alt で複製、スマートガイド `snapMove`／グリッド）、scale（8つのつまみ、Shift で縦横比、Alt で中心から）、rotate（四隅の外側、Shift で 15°）、marquee、draw（長方形・楕円・直線）、pencil（`rdp` で間引き、`smoothNodes` でなめらかに）、penHandle（ペン。最初のアンカーで閉じる）、nodes／handle（ダイレクト選択。一部のアンカーを動かす長方形・楕円はパスに変える。押しただけならそのアンカーだけを選ぶ）。ダブルクリックは座標から要素を探す（ポインターのキャプチャーで対象がキャンバスになるため）：アンカーでスムーズ／コーナー（`toggleSmooth`）、線の上でアンカー追加（`addAnchorAt`、ド・カステリョで分割）、文字で編集
  - **文字の編集**：`#textEdit`（textarea、`field-sizing:content`）をその位置に重ね、入力のたびに `doc` に反映。編集中の SVG の文字は隠す。空で確定すると削除
  - **パネル**：プロパティ（変形 X・Y は外枠、W・H は1つならそのオブジェクトの大きさ、角度、反転・90° 回転／塗り／線／不透明度・角丸／文字／整列・分布／重ね順・グループ・パスに変換・複製・削除／アートボード）とレイヤー（一番上の階層の一覧、表示・ロック、ダブルクリックで名前、ドラッグで重ね順）。何も選んでいないときの塗り・線は次に描くもの（`defStyle`、文字は `textDef`）
  - **吸着**（R0.2.0、Illustrator に合わせた）：`snapCands(exTops, skip)` が候補を作る（`xs`・`ys`＝アートボードとほかのオブジェクトの端・中央、`pts`＝アンカーポイント（文字・画像は外枠の角）、`lx`・`ly`＝それに pts の縦横の線を足したもの。ラベル `l` 付き）。描く道具のマウスを動かしている間の候補は `hoverCands()`（`render` で作り直し）
    - スマートガイド（`snapObj`、既定オン、Ctrl+U）：移動（`snapMove`、外枠の左・中央・右／上・中央・下）、拡大縮小（`scaleSel`：ドラッグしている辺のワールド座標を `snap1` で合わせ、拡大率に戻す。枠が傾いているときはしない。Shift の縦横比固定でも近い方の辺で合わせる）
    - ポイントにスナップ（`snapPt`、既定オン）と点の吸着 `smartPt`（グリッド → アンカー → 縦横の線）：ダイレクト選択でアンカーを動かす（動かしているアンカーは `skip` で外す）、ペンの点、直線・長方形・楕円の始点と終点。描く道具では押す前から吸着する場所（`hoverGuides`・`hoverPt`）を表示
    - Ctrl（⌘）を押している間は吸着のオン・オフを逆にする（R0.2.1、`snapInv`。`smartOn`・`ptOn`・`gridOn` が設定の値と逆を返す。ポインターのイベントの ctrlKey と Ctrl の keydown／keyup・window の blur で切り替え、下の帯のボタンは効いている状態を点線で表示）
    - ガイドはピンクの線、ラベル（端・中央・アンカー・アートボード・グリッド）はマウスの右上。下の帯の「スマートガイド」「ポイント」「グリッド」で切り替え（`toggleSnap`）
  - **キーオブジェクト**（R0.2.0、`keyId`）：選択ツールで2つ以上選んでいるとき、選んであるものを Shift なしで押して離すと（動かさなければ）キーオブジェクトになり太い枠（`.hk`）。整列（`align`）はそれを基準にし、キーオブジェクトは動かない。分布はキーオブジェクトを使わない。整列の基準の選択（`alTo`：auto／board）
  - **R0.3.0 で足したもの**
    - アンカーを扱う道具は `isD()`（`direct`・`anchor`・`lasso`）で `dsel` を共有。アンカーポイントツール（`downAnchorT`、drag `pull`：押しただけならコーナー、ドラッグでハンドル。ハンドルは `split` で片側だけ）、なげなわ（drag `lasso`→`finishLasso`、`inPoly`）
    - 多角形・スター・円弧・スパイラル（`NEW_SHAPES`、`shapeSubsOf`、drag `draw`。道具の設定 `toolOpt {sides,points,ratio,turns,decay}`、ドラッグ中の ↑↓ で変える）
    - 回転・リフレクト・拡大縮小の道具（`XF_TOOLS`、`downXform`→drag `xform`→`xformMove`。`toolOrigin`＝クリックで置いた基準点、無ければ `selCenter()`。選択が変わると戻す。Alt で `keepOrig`）
    - 変形の繰り返し（`xfRec`：`{D}` はそのままの変形、`{L}` は選んだものの中央を基準にかける。`copy`・`sc`）。移動・拡大縮小・回転のドラッグ、道具、ダイアログ、矢印キーで記録し、Ctrl+D の `again()` が `applyXf` でかける（記録が無ければ複製）
    - ダイアログ `xfDlg`（`xfDialog(mode,origin)`・`xfGo(copy)`。回転の角度・移動の角度は Illustrator と同じく反時計回り・上向きが＋）
    - 変形パネルの基準点 `refPt`（0〜8、`refUV()`）：X・Y の表示、`moveTo`・`setSize`・`flip`・`rotateBy` の基準
    - 連結 `joinCmd`／`joinEnds`（端点 {id,si,first}、`revSub` で向きを合わせ、重なれば1点に）。ペンの続き（`hitOpenEnd`、そのサブパスを `subs[0]` に移す）、描画中にほかの端点でつなぐ、最後のアンカーで `retract`・`outOnly`
    - 複合パス `makeCompound`（パス化して `subs` を1つに、`rule:'evenodd'`、一番後ろの形のスタイル）／`releaseCompound`
    - グループ編集モード（`isoId`）：`cont()`／`setCont()` が今の編集の場所（そのグループの `children` か `doc.objs`）。作る・全選択・複製・グループ・重ね順・囲んで選ぶ・貼り付けはこれを使う。`topOf` は編集中のグループの直下で止まる。`render` で `isoPath` を作り、外側は `svgOf` で `<g opacity=".3" pointer-events="none">` に包む。`#isoBar`、Esc で1段上へ
    - スウォッチ（`SW_DEF`、localStorage `swatches`・`recentColors`、`setPaint`・`addRecent`）、「選択」メニュー（`showMenu` を右クリックのメニューと共用、`selectSame`・`selectInverse`）
  - **R0.4.0 で足したもの**
    - パスファインダー `pathfinder(mode)`（unite・minus・inter・excl・divide・trim・minusBack）：`pfRegion` が形を細かい折れ線にして（区間 `P.segs` ごとに t を覚える。曲線は長さ 1.5 ごと・8〜200 分割）、`polygonClipping` で計算。`pfBuild` が結果の頂点を `pfTags`（どの区間のどの t の上か）で元の区間に戻し、同じ区間で続く辺を `pfSub` でその区間の t0〜t1 の曲線にする（交点の位置の誤差は 0.02 くらい）。塗りの規則は evenodd はそのまま、nonzero は一番大きい輪と同じ向きを足し逆向きを引く近似。グループは中の形を合わせた1つの形。結果は `rule:'evenodd'` のパス（分割・刈り込みは線なしの形のグループ）。色は合体・交差・中マド・背面で型抜きは一番前、前面で型抜きは一番後ろ
    - プロパティの出し分け（`syncPanel`）：何も選んでいない＝アピアランス（次に描く色）・アートボード、選んだ＝変形・アピアランス・クイック操作・整列（等間隔は3つ以上）、2つ以上＝パスファインダー。文字・道具の設定は今までどおり
    - アピアランス：塗り・線の色の四角（`fBtn`・`sBtn`、左の `indF`・`indS` も）で `#pop` のポップアップ（`openPop(which,anchor)`、`popFill`・`popStroke`・`popLine`、スウォッチ `#swBox` は塗り・線のときだけ。スウォッチは `popWhich` に色を付け、Shift でもう一方）。線の種類・線端・角は下線の「線」（`sDet`）
    - クイック操作 `renderQA`：選んでいるものに使える操作のボタンだけを `#qaBtns` に作る（`data-act` は ACT、クリックはまとめて受ける）
    - 各項目（`#tab-prop details[id]`）の開閉を localStorage `panelOpen` に覚える（設定の書き出しにも入る）
  - **R0.4.1**：レイヤーの一覧は中身が変わったときだけ作り直し（`layersKey`）、選択が変わっただけなら印だけ変える（作り直すと2回目のクリックが別の要素に当たり、ダブルクリックが届かなかった）。名前は `startRename`：一番上の階層は一覧の中の入力欄（Enter で決定・Esc でやめる、入力中は `renaming` で作り直さない）、グループの中のものは入力の画面。右クリックの「名前を変更」
  - **元に戻す**：`commit()` が `doc` の JSON を履歴に積む（300 回・合計約 150MB まで）
  - **ファイル**：保存は SVG に、編集用のデータ（`doc` の JSON）を `<metadata id="vector-editor-data">` に入れる（`docSVG`）。開くときにそれがあればそのまま戻し、無ければ `importSVG` で取り込む（見えない `#importHost` に入れて `getComputedStyle` で CSS のクラスも読む。rect・circle・ellipse・line・polyline・polygon・path（`parsePathD`：M L H V C S Q T A Z、円弧は `arcToCubics`）・text・image・g・use・入れ子の svg。グラデーションは最初と最後の色。script・foreignObject・on〜 属性は取り除く。clipPath・mask・filter などは無視）。File System Access API（読込・上書き・名前を付けて保存）、使えなければ input とダウンロード。前回のフォルダを開く（`pickFile`、IndexedDB の `handles`：`lastDoc`・`lastExport`・`appFile`・`settingsDir`）
  - **書き出し**：PNG・JPEG（SVG を画像にして canvas に描く `rasterize`、倍率・透明）・SVG（編集用のデータなし）。範囲はアートボードか選んでいるもの。**配置**：画像（data: URL で埋め込む、アートボードの 8 割に収まる大きさ）と SVG（取り込んでグループに）。ドラッグ＆ドロップでも（空のときの SVG 1つは開く）
  - **コピー・貼り付け**（R0.4.1 から）：コピーは選んだものを PNG（`pngOfSel`、背景透明・3 倍まで・長い辺 4000px まで）にして `navigator.clipboard.write` で入れる（Excel・Word などに図として貼れる）。同時に SVG の文字（`clipData`、`<metadata id="vector-editor-clip">` に JSON）を `clipLocal` と localStorage `vectorEditor.v1.clip`（画像の目印 `imgSig`＝大きさと 8×8 の色、と時刻）に覚え、貼り付けた画像がその目印と合えば（`ownClip`）SVG のほうを貼る（ほかのタブでも編集できる形）。Clipboard API で画像を書けないブラウザは今までどおり SVG の文字。右クリックの「SVG の文字としてコピー」（`copySvgText`）もある。以前の説明：貼り付けはそのデータがあればそのまま、無ければ SVG として取り込み、画像も貼れる。同じものを続けて貼ると 10 ずつずらす
  - **一時保存**：変更のたびに IndexedDB `vectorEditor` の `kv`（キー `draft`、ファイルのハンドルも）に保存し、開いたときに復元する
  - テーマ（`vectorEditor.v1.theme`）、「更新を確認」（タイトルを押した全般の設定。ルートの `CLAUDE.md` のとおり）、「この版の HTML を保存」、設定の書き出し・読み込み・フォルダへの自動保存（`SETTING_KEYS`：theme・showGrid・gridSize・snapGrid・snapObj・snapPt・alTo・scaleStroke・nudge・defStyle・panelTab・textDef・toolOpt・refPt・swatches・recentColors、ファイル名 `vector-editor-settings.json`）
- **今の状態**（2026-12-19 時点）：R0.4.1（コピーを PNG にして Excel・Word などに図として貼れるように、このエディタへは編集できる形で貼る。レイヤー・グループの名前をダブルクリックで変えられなかったのを直した）。R0.4.0（パスファインダー、プロパティのパネルの整理：出し分け・アピアランスのポップアップ・クイック操作・開閉の記憶）。R0.3.0（多角形・スター・円弧・スパイラル、回転・リフレクト・拡大縮小の道具とダイアログ、変形の繰り返し Ctrl+D、基準点、アンカーポイントツール、なげなわ、連結 Ctrl+J とペンの続き、複合パス、グループ編集モード、スウォッチ、「選択」メニュー、道具ボタンを2列に）。R0.2.1（Ctrl を押している間は吸着を逆にする、設定ボタンを歯車＋「設定」の文字に）。R0.2.0（大きさを変えるときのスマートガイド、ポイントにスナップ、キーオブジェクトに整列、吸着の切り替えボタン）。R0.1.0（最初の版）。こちらの Chromium で、図形・ペン・鉛筆・文字を描く、移動・拡大縮小・回転・Alt 複製、アンカーの移動・追加、グループ・元に戻す、保存した SVG を開き直す、ほかの SVG の取り込み、PNG 書き出し、R0.2.0 の吸着とキーオブジェクトの整列、R0.3.0 の各機能（多角形・スター・円弧・スパイラル、複合パスの穴は押しても選ばれない、連結・ペンの続き・別のパスへのつなぎ、アンカーポイントツール・なげなわ、回転ツールの Alt コピー＋ Ctrl+D の繰り返し、各ダイアログ、基準点、スウォッチ、グループ編集モード、選択メニュー）、R0.4.0 のパスファインダー（四角と円・円どうしの7種類、辺を共有する四角の合体、複合パスとの合体、回転した楕円とスター、重ならないとき・文字を含むときのメッセージ、元に戻す）とパネル（出し分け、ポップアップの開閉、開閉の記憶）、R0.4.1 のコピー（クリップボードに PNG が入る、それを貼るとこのエディタでは元の形、ほかの画像は画像として配置）と名前の変更を確認。Excel・Word への貼り付けは実機での確認がまだ。実際の PC（Edge）での確認はまだ
  - 次の候補（ユーザーと決めた順）：クリッピングマスク、本当のレイヤー（レイヤーのフォルダ・グループの中を一覧で開く）、定規とガイド。ほかに線の矢印、エリア内文字、複数のアートボード、文字のアウトライン化、iPhone 向けの画面（ツールを下に並べる、指2本での拡大縮小・移動、ホーム画面アプリの共通部品）
