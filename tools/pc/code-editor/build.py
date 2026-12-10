#!/usr/bin/env python3
"""コードエディタ：lib フォルダの CodeMirror のバンドルを code-editor.html の中に埋め込む。

  python3 build.py

- 編集するのは code-editor.html の本体（<!-- LIBS:BEGIN --> 〜 <!-- LIBS:END --> 以外）だけ
- このスクリプトは <!-- LIBS:BEGIN --> 〜 <!-- LIBS:END --> の間を、
  lib/codemirror.bundle.min.js（window.CM）と lib/THIRD_PARTY_LICENSES.txt で作り直す
- バンドル自体を作り直すとき（ライブラリの追加・更新）は、先に
    cd lib && npm install && npm run bundle
  を実行する。lib/node_modules があれば THIRD_PARTY_LICENSES.txt もここで作り直す
- 外部のライブラリは使わない（Python 標準ライブラリだけ）
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, 'code-editor.html')
LIB = os.path.join(HERE, 'lib')
BUNDLE = os.path.join(LIB, 'codemirror.bundle.min.js')
LICENSES = os.path.join(LIB, 'THIRD_PARTY_LICENSES.txt')
BEGIN, END = '<!-- LIBS:BEGIN -->', '<!-- LIBS:END -->'


def make_licenses():
    nm = os.path.join(LIB, 'node_modules')
    if not os.path.isdir(nm):
        return
    out = 'Third-party licenses / 同梱ライブラリのライセンス\n\n'
    pkgs = sorted(glob.glob(os.path.join(nm, '*', 'package.json')) + glob.glob(os.path.join(nm, '@*', '*', 'package.json')))
    for p in pkgs:
        d = os.path.dirname(p)
        if 'esbuild' in d:
            continue  # バンドルを作る道具（埋め込まない）
        j = json.load(open(p, encoding='utf-8'))
        lic = [f for f in os.listdir(d) if f.upper().startswith(('LICENSE', 'LICENCE'))]
        text = open(os.path.join(d, lic[0]), encoding='utf-8').read().strip() if lic else '(license: %s)' % j.get('license')
        out += '=' * 70 + '\n%s %s (%s)\n' % (j['name'], j['version'], j.get('license')) + '=' * 70 + '\n' + text + '\n\n'
    notice = os.path.join(LIB, 'pyodide', 'LICENSE.txt')
    if os.path.exists(notice):   # Python の実行環境（lib/pyodide、HTML には埋め込まない）
        out += '=' * 70 + '\nPyodide（lib/pyodide）\n' + '=' * 70 + '\n' + open(notice, encoding='utf-8').read().strip() + '\n\n'
    open(LICENSES, 'w', encoding='utf-8').write(out)


def safe_script(js):
    # <script> の中で HTML として誤認されないようにする（JS としての意味は変わらない）
    return js.replace('</script', '<\\/script').replace('<!--', '<\\!--')


def main():
    make_licenses()
    html = open(HTML, encoding='utf-8').read()
    if html.count(BEGIN) != 1 or html.count(END) != 1:
        sys.exit(f'{BEGIN} と {END} が1つずつ必要です')
    js = open(BUNDLE, encoding='utf-8').read().strip()
    lic = open(LICENSES, encoding='utf-8').read().replace('</', '<\\/')
    out = (BEGIN + '\n<!-- 同梱ライブラリ（CodeMirror 6 ほか、window.CM）。build.py が作成。手で編集しない -->\n'
           '<script id="cmBundle">\n' + safe_script(js) + '\n</script>\n'
           '<script type="text/plain" id="thirdPartyLicenses">\n' + lic + '</script>\n' + END)
    html = re.sub(re.escape(BEGIN) + '.*?' + re.escape(END), lambda m: out, html, flags=re.S)
    open(HTML, 'w', encoding='utf-8').write(html)
    print('code-editor.html: %.2f MB' % (len(html.encode('utf-8')) / 1e6))


if __name__ == '__main__':
    main()
