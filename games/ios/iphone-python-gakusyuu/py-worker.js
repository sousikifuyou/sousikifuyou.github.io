/* Python 学習ノート：Python を動かす Worker（Pyodide）
   本体の画面とは postMessage でやりとりする。
   ・init  → Pyodide を読み込む（lib/pyodide/、2回目からはサービスワーカーのキャッシュから）
   ・run   → コードを実行（毎回新しい名前空間）。check があれば続けて答え合わせのコードを実行
   出力はためておき、まとめて本体に送る（print が多くても画面が固まらないように）。
   入力（input()）は、実行前に渡された行を順に返す（iPhone の Safari では実行中に入力を待てないため）。 */
import { loadPyodide } from './lib/pyodide/pyodide.mjs';

// 利用者のコード（Python からは js モジュールで Worker の機能に触れる）が、同じサイトのほかのツールの保存データを
// 読み書きできないよう、保存の機能（IndexedDB・Cache・OPFS）と、別の Worker を作る機能を先に取り除く
function lockStorage() {
  const names = ['indexedDB', 'caches', 'cookieStore', 'BroadcastChannel', 'Worker', 'SharedWorker', 'webkitRequestFileSystem', 'webkitRequestFileSystemSync', 'webkitResolveLocalFileSystemURL', 'webkitResolveLocalFileSystemSyncURL'];
  const lock = (obj, list) => {
    for (const n of list) {
      for (let o = obj; o; o = Object.getPrototypeOf(o)) if (Object.hasOwn(o, n)) delete o[n];
      Object.defineProperty(obj, n, { value: undefined, writable: false, configurable: false });
    }
  };
  lock(self, names);
  lock(navigator, ['storage', 'storageBuckets', 'serviceWorker', 'webkitTemporaryStorage', 'webkitPersistentStorage']);
}
lockStorage();

let py = null, runFn = null;
const post = (type, data) => postMessage(Object.assign({ type }, data || {}));
const dec = new TextDecoder();
const OUT_LIMIT = 60000;      // これより多く出力したら止める（無限ループの print 対策）
let buf = [], bufLen = 0, total = 0, lastFlush = 0;
function flush() {
  if (!buf.length) return;
  post('out', { parts: buf });
  buf = []; bufLen = 0; lastFlush = Date.now();
}
function write(kind, text) {
  if (!text) return;
  total += text.length;
  if (total > OUT_LIMIT) {
    if (total - text.length <= OUT_LIMIT) { buf.push(['err', '\n（出力が多すぎるため、途中で止めました）\n']); flush(); }
    throw new Error('__PYGAKU_OUT_LIMIT__');
  }
  const last = buf[buf.length - 1];
  if (last && last[0] === kind) last[1] += text; else buf.push([kind, text]);
  bufLen += text.length;
  if (bufLen > 4000 || Date.now() - lastFlush > 120) flush();
}
self.__pyOut = t => write('out', t);
self.__pyErr = t => write('err', t);
self.__pyIn = t => write('in', t);

const SETUP = String.raw`
import sys, builtins, traceback, io, re, tokenize, unicodedata

class _W(io.TextIOBase):
    def __init__(self, fn): self._fn = fn
    def writable(self): return True
    def write(self, s):
        s = str(s)
        self._fn(s)
        return len(s)
    def flush(self): pass

import js
_out = _W(js.__pyOut)
_err = _W(js.__pyErr)

class _Tee(io.TextIOBase):
    """画面に出しつつ、答え合わせ用に出力をためる"""
    def __init__(self): self.buf = []
    def writable(self): return True
    def write(self, s):
        s = str(s)
        self.buf.append(s)
        _out.write(s)
        return len(s)
    def flush(self): pass
    def text(self): return ''.join(self.buf)

_lines = []
def _input(prompt=''):
    prompt = str(prompt)
    if prompt:
        sys.stdout.write(prompt)
    if not _lines:
        sys.stdout.write('\n')
        raise EOFError('入力がありません（「入力」の欄に、input() に渡す値を1行ずつ書いてください）')
    v = _lines.pop(0)
    so = sys.stdout
    if isinstance(so, _Tee):
        so.buf.append(v + '\n')
        js.__pyIn(v + '\n')
    else:
        so.write(v + '\n')
    return v
builtins.input = _input

def _fmt_exc(e):
    """利用者のコードの部分だけのトレースバック"""
    te = traceback.TracebackException.from_exception(e)
    frames = [f for f in te.stack if f.filename in ('<コード>', '<答え合わせ>')]
    te.stack = traceback.StackSummary.from_list(frames)
    return ''.join(te.format())

def _line_of(e):
    if isinstance(e, SyntaxError) and e.filename == '<コード>':
        return e.lineno or 0
    tb = e.__traceback__
    ln = 0
    while tb:
        if tb.tb_frame.f_code.co_filename == '<コード>':
            ln = tb.tb_lineno
        tb = tb.tb_next
    return ln

class _Stop(Exception): pass

def _look(v):
    """見た目がほぼ同じ文字をそろえる（全角・半角、× と x、記号の前後のスペースなど）。リストなどは中の文字も"""
    if isinstance(v, str):
        s = unicodedata.normalize('NFKC', v).replace('×', 'x').replace('−', '-').replace('\ufeff', '')
        s = re.sub(r'\s+', ' ', s).strip()
        return re.sub(r' ?([^\w\s]) ?', r'\1', s)
    if isinstance(v, (list, tuple)):
        return type(v)(_look(x) for x in v)
    if isinstance(v, dict):
        return {_look(k): _look(x) for k, x in v.items()}
    return v

def _bare(code):
    """コードからコメントとスペースを除く（書き方の確認用）"""
    skip = (tokenize.COMMENT, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER)
    try:
        toks = [t for t in tokenize.generate_tokens(io.StringIO(code).readline) if t.type not in skip]
    except Exception:
        return code
    out, prev = [], ''
    for t in toks:
        if prev and t.string and (prev[-1].isalnum() or prev[-1] == '_') and (t.string[0].isalnum() or t.string[0] == '_'):
            out.append(' ')
        out.append(t.string)
        prev = t.string
    return ''.join(out)

def _run(code, lines, check, check_lines):
    """code を実行し、check があれば答え合わせ。結果は dict で返す"""
    global _lines
    res = {'ok': True, 'etype': '', 'emsg': '', 'line': 0, 'checks': None}
    ns = {'__name__': '__main__'}
    tee = _Tee()
    sys.stdout, sys.stderr = tee, _err
    _lines = list(lines)
    try:
        exec(compile(code, '<コード>', 'exec'), ns)
    except BaseException as e:
        if 'PYGAKU_OUT_LIMIT' in str(e):
            res.update(ok=False, etype='OutputLimit', emsg='')
        else:
            res.update(ok=False, etype=type(e).__name__, emsg=str(e), line=_line_of(e))
            if not isinstance(e, SystemExit) or e.code not in (None, 0):
                try: _err.write(_fmt_exc(e))
                except Exception: pass
            else:
                res['ok'] = True
    finally:
        sys.stdout, sys.stderr = _out, _err
    if check is not None and res['ok']:
        results = []
        ns['__out__'] = tee.text()
        def chk(cond, msg):
            if callable(cond):
                try:
                    cond = cond()
                except Exception as e:
                    results.append([False, str(msg) + '（エラー：' + type(e).__name__ + ': ' + str(e) + '）'])
                    return False
            results.append([bool(cond), str(msg)])
            return bool(cond)
        def eq(fn, expected, label):
            try:
                v = fn() if callable(fn) else fn
            except Exception as e:
                results.append([False, str(label) + ' → エラー（' + type(e).__name__ + ': ' + str(e) + '）'])
                return False
            ok = (v == expected) and (type(v) is not bool or type(expected) is bool)
            if ok:
                results.append([True, str(label) + ' → ' + repr(v)])
            else:
                near = '。見た目は似ていますが、全角・半角やスペースなどが違います' if _look(v) == _look(expected) and v != expected else ''
                results.append([False, str(label) + ' → ' + repr(v) + '（正しくは ' + repr(expected) + near + '）'])
            return ok
        def shown(fn, expected, label):
            """画面に表示した文字の答え合わせ。全角・半角などの見た目だけの違いは合格にする"""
            try:
                v = fn()
            except Exception:
                return eq(fn, expected, label)
            if v != expected and _look(v) == _look(expected):
                results.append([True, str(label) + ' → ' + repr(v) + '（お手本とは全角・半角やスペースなどが少し違いますが、合格です）'])
                return True
            return eq(v, expected, label)
        def out_lines(s=None):
            s = ns['__out__'] if s is None else s
            return [l.rstrip() for l in s.strip().splitlines()]
        def last_line(s=None):
            L = out_lines(s)
            return L[-1] if L else ''
        def run_again(*inputs):
            """同じコードを別の入力でもう一度実行し、出力を返す（画面には出さない）"""
            global _lines
            saved = sys.stdout
            class _Q(io.TextIOBase):
                def __init__(self): self.buf = []
                def writable(self): return True
                def write(self, s): self.buf.append(str(s)); return len(s)
            q = _Q(); sys.stdout = q
            _lines = [str(x) for x in inputs]
            try:
                exec(compile(code, '<コード>', 'exec'), {'__name__': '__main__'})
            finally:
                sys.stdout = saved
            return ''.join(q.buf)
        ns['check'] = chk
        ns['eq'] = eq
        ns['shown'] = shown
        ns['look'] = _look
        ns['__bare__'] = _bare(code)
        ns['out_lines'] = out_lines
        ns['last_line'] = last_line
        ns['run_again'] = run_again
        ns['__code__'] = code
        _lines = list(check_lines)
        try:
            exec(compile(check, '<答え合わせ>', 'exec'), ns)
        except BaseException as e:
            if 'PYGAKU_OUT_LIMIT' in str(e):
                results.append([False, '出力が多すぎます'])
            else:
                results.append([False, '答え合わせの途中でエラー：' + type(e).__name__ + ': ' + str(e)])
        finally:
            sys.stdout, sys.stderr = _out, _err
        res['checks'] = results
    return res
`;

async function init() {
  const base = new URL('./lib/pyodide/', self.location.href).href;
  py = await loadPyodide({ indexURL: base, env: { PYTHONUNBUFFERED: '1', PYTHONHASHSEED: '0' } });
  py.runPython(SETUP);
  runFn = py.globals.get('_run');
  const ver = py.runPython('import sys; sys.version.split()[0]');
  post('ready', { version: py.version, python: ver });
}

onmessage = async e => {
  const m = e.data;
  if (m.type === 'init') {
    try { await init(); } catch (err) { post('fail', { text: String(err && err.message || err) }); }
    return;
  }
  if (m.type === 'run') {
    total = 0; buf = []; bufLen = 0; lastFlush = Date.now();
    let r = null;
    try {
      const out = runFn(m.code, py.toPy(m.lines || []), m.check == null ? null : m.check, py.toPy(m.checkLines || []));
      r = out.toJs({ dict_converter: Object.fromEntries });
      out.destroy();
    } catch (err) {
      r = { ok: false, etype: 'Internal', emsg: String(err && err.message || err), line: 0, checks: null };
    }
    flush();
    post('done', { id: m.id, result: r });
  }
};
