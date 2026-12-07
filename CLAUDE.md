# CLAUDE.md

このリポジトリで作業を始めるときは、まず `README.md` を読んでください。
各ソフトの「何をするか・仕組み・今の状態」と、共通の開発ルールをまとめています。

- 変更は作業用ブランチ → PR → main（main に直接コミットしない）
- ソフトを更新したら、ファイル内の版数・更新履歴に加えて、README の「ソフト一覧」と、そのソフトの「今の状態」も更新する
- ソフトを追加・移動したら、`index.html` のリンクと README のフォルダ構成も更新する
- ローカルLLM は `tools/pc/local-llm-html/folder/local-llm.html` を編集し、`python3 build.py` で単体版を作り直す（詳しくはフォルダ内の README）
