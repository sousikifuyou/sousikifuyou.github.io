#!/usr/bin/env python3
"""ベクトル検索：lib フォルダのライブラリを html-vector-search.html の中に埋め込む。

  python3 build.py

- 編集するのは html-vector-search.html の本体（<!-- LIBS:BEGIN --> より上）だけ
- このスクリプトは <!-- LIBS:BEGIN --> 〜 <!-- LIBS:END --> の間を、lib フォルダの中身
  （gzip＋base64）で作り直す。ライブラリを差し替えたときに実行する
- 外部のライブラリは使わない（Python 標準ライブラリだけ）
"""
import base64, gzip, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, 'html-vector-search.html')
LIB = os.path.join(HERE, 'lib')

# data-lib の名前 → lib フォルダのファイル（html-vector-search.html の LIB_FILES と同じ）
LIBS = [
    ('transformers', 'transformers/transformers.min.js'),
    ('ortmjs', 'transformers/ort-wasm-simd-threaded.mjs'),
    ('ortwasm', 'transformers/ort-wasm-simd-threaded.wasm'),
    ('pdf', 'pdfjs/pdf.min.mjs'),
    ('pdfworker', 'pdfjs/pdf.worker.min.mjs'),
    ('xlsx', 'sheetjs/xlsx.mjs'),
]
LICENSES = [
    ('@huggingface/transformers 4.3.2 (Apache-2.0)', 'transformers/LICENSE'),
    ('onnxruntime-web 1.31.0-dev.20260914-8d85527a0 (MIT)', 'transformers/LICENSE-onnxruntime-web'),
    ('pdfjs-dist 4.10.38 (Apache-2.0)', 'pdfjs/LICENSE'),
    ('SheetJS CE 0.20.3 (Apache-2.0)', 'sheetjs/LICENSE'),
]
BEGIN, END = '<!-- LIBS:BEGIN -->', '<!-- LIBS:END -->'


def block(name, data):
    b = base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()
    lines = '\n'.join(b[i:i + 1000] for i in range(0, len(b), 1000))
    return f'<script type="application/octet-stream" data-lib="{name}">\n{lines}\n</script>\n'


def main():
    html = open(HTML, encoding='utf-8').read()
    if html.count(BEGIN) != 1 or html.count(END) != 1:
        sys.exit(f'{BEGIN} と {END} が1つずつ必要です')

    out = BEGIN + '\n<!-- 同梱ライブラリ（gzip＋base64。必要なときだけ取り出して使う。build.py が作成。手で編集しない） -->\n'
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
    out += '<script type="text/plain" id="thirdPartyLicenses">\n' + lic + '</script>\n' + END

    html = re.sub(re.escape(BEGIN) + '.*?' + re.escape(END), lambda m: out, html, flags=re.S)
    open(HTML, 'w', encoding='utf-8').write(html)
    print(f'html-vector-search.html を作成しました（{len(html.encode()) / 1e6:.2f} MB）')


if __name__ == '__main__':
    main()
