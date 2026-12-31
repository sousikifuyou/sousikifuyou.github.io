#!/usr/bin/env python3
"""ローカルLLM：フォルダ版（folder/local-llm.html ＋ folder/lib）から単体版（local-llm.html 1ファイル）を作る。

  python3 build.py

- 編集するのはフォルダ版の folder/local-llm.html だけ。単体版の local-llm.html は毎回このスクリプトで作り直す
- 単体版では EDITION を 'single' にし、lib フォルダのライブラリを gzip＋base64 にしてファイルの最後に埋め込む
  （PDF の文字対応表 cmaps はまとめて1つの JSON に。各ライブラリのライセンス全文も入れる）
- 外部のライブラリは使わない（Python 標準ライブラリだけ）
"""
import base64, gzip, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'folder', 'local-llm.html')
LIB = os.path.join(HERE, 'folder', 'lib')
OUT = os.path.join(HERE, 'local-llm.html')

# data-lib の名前 → lib フォルダのファイル（local-llm.html の LIB_FILES と同じ）
LIBS = [
    ('webllm', 'web-llm/web-llm.min.js'),
    ('pdf', 'pdfjs/pdf.min.mjs'),
    ('pdfworker', 'pdfjs/pdf.worker.min.mjs'),
    ('mammoth', 'mammoth/mammoth.browser.min.js'),
    ('xlsx', 'sheetjs/xlsx.mjs'),
    ('cpexcel', 'sheetjs/cpexcel.full.mjs'),
    ('transformers', 'transformers/transformers.min.js'),
    ('ortmjs', 'transformers/ort-wasm-simd-threaded.mjs'),
    ('ortwasm', 'transformers/ort-wasm-simd-threaded.wasm'),
]
LICENSES = [
    ('@mlc-ai/web-llm 0.2.85 (Apache-2.0)', 'web-llm/LICENSE'),
    ('pdfjs-dist 4.10.38 (Apache-2.0)', 'pdfjs/LICENSE'),
    ('mammoth 1.13.1 (BSD-2-Clause)', 'mammoth/LICENSE'),
    ('SheetJS CE 0.20.3 (Apache-2.0)', 'sheetjs/LICENSE'),
    ('@huggingface/transformers 4.3.2 (Apache-2.0)', 'transformers/LICENSE'),
    ('onnxruntime-web 1.31.0-dev.20260914-8d85527a0 (MIT)', 'transformers/LICENSE-onnxruntime-web'),
]
EDITION_LINE = "const EDITION = 'folder'; // build.py が単体版では 'single' に書き換える"


def block(name, data):
    b = base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()
    lines = '\n'.join(b[i:i + 1000] for i in range(0, len(b), 1000))
    return f'<script type="application/octet-stream" data-lib="{name}">\n{lines}\n</script>\n'


def main():
    src = open(SRC, encoding='utf-8').read()
    if src.count(EDITION_LINE) != 1:
        sys.exit('EDITION の行が見つかりません：' + EDITION_LINE)
    html = src.replace(EDITION_LINE, EDITION_LINE.replace("'folder'", "'single'"))

    out = '\n<!-- ===== 同梱ライブラリ（gzip＋base64。必要なときだけ取り出して使う。build.py が作成） ===== -->\n'
    for name, path in LIBS:
        out += block(name, open(os.path.join(LIB, path), 'rb').read())
    cdir = os.path.join(LIB, 'pdfjs', 'cmaps')
    cmaps = {f[:-6]: base64.b64encode(open(os.path.join(cdir, f), 'rb').read()).decode()
             for f in sorted(os.listdir(cdir)) if f.endswith('.bcmap')}
    out += block('cmaps', json.dumps(cmaps, separators=(',', ':')).encode())
    lic = 'Third-party licenses / 同梱ライブラリのライセンス\n\n'
    for title, path in LICENSES:
        text = open(os.path.join(LIB, path), encoding='utf-8').read().replace('</', '<\\/')
        lic += '=' * 70 + '\n' + title + '\n' + '=' * 70 + '\n' + text.strip() + '\n\n'
    out += '<script type="text/plain" id="thirdPartyLicenses">\n' + lic + '</script>\n'
    out += '<!-- ===== 同梱ライブラリここまで ===== -->\n'

    i = html.rindex('</body>')
    html = html[:i] + out + html[i:]
    open(OUT, 'w', encoding='utf-8').write(html)
    print(f'{os.path.relpath(OUT, HERE)} を作成しました（{len(html.encode()) / 1e6:.2f} MB）')


if __name__ == '__main__':
    main()
