// コードエディタに埋め込む CodeMirror 6 のバンドルの入口。
// npm run bundle → codemirror.bundle.min.js（window.CM）→ python3 ../build.py で HTML に埋め込む
export * as state from '@codemirror/state';
export * as view from '@codemirror/view';
export * as commands from '@codemirror/commands';
export * as language from '@codemirror/language';
export * as search from '@codemirror/search';
export * as autocomplete from '@codemirror/autocomplete';
export * as lint from '@codemirror/lint';
export { tags } from '@lezer/highlight';
export { showMinimap } from '@replit/codemirror-minimap';
export { indentationMarkers } from '@replit/codemirror-indentation-markers';
export { marked } from 'marked';
export { MergeView, diff as textDiff } from '@codemirror/merge';
export { default as emmetExpand, extract as emmetExtract } from 'emmet';

import { javascript, javascriptLanguage } from '@codemirror/lang-javascript';
import { html } from '@codemirror/lang-html';
import { css } from '@codemirror/lang-css';
import { json, jsonParseLinter } from '@codemirror/lang-json';
import { markdown, markdownLanguage } from '@codemirror/lang-markdown';
import { python } from '@codemirror/lang-python';
import { xml } from '@codemirror/lang-xml';
import { sql } from '@codemirror/lang-sql';
import { cpp } from '@codemirror/lang-cpp';
import { java } from '@codemirror/lang-java';
import { rust } from '@codemirror/lang-rust';
import { php } from '@codemirror/lang-php';
import { yaml } from '@codemirror/lang-yaml';
import { StreamLanguage } from '@codemirror/language';
import { shell } from '@codemirror/legacy-modes/mode/shell';
import { powerShell } from '@codemirror/legacy-modes/mode/powershell';
import { go } from '@codemirror/legacy-modes/mode/go';
import { ruby } from '@codemirror/legacy-modes/mode/ruby';
import { lua } from '@codemirror/legacy-modes/mode/lua';
import { swift } from '@codemirror/legacy-modes/mode/swift';
import { toml } from '@codemirror/legacy-modes/mode/toml';
import { properties } from '@codemirror/legacy-modes/mode/properties';
import { dockerFile } from '@codemirror/legacy-modes/mode/dockerfile';
import { diff } from '@codemirror/legacy-modes/mode/diff';
import { csharp, kotlin, dart } from '@codemirror/legacy-modes/mode/clike';
import { vb } from '@codemirror/legacy-modes/mode/vb';
import { vbScript } from '@codemirror/legacy-modes/mode/vbscript';
import { r } from '@codemirror/legacy-modes/mode/r';
import { perl } from '@codemirror/legacy-modes/mode/perl';
import { stex } from '@codemirror/legacy-modes/mode/stex';
import { nginx } from '@codemirror/legacy-modes/mode/nginx';

const L = m => () => StreamLanguage.define(m);
// 言語名 → 拡張機能を返す関数
export const langs = {
  javascript: () => javascript({ jsx: true }),
  typescript: () => javascript({ typescript: true }),
  tsx: () => javascript({ jsx: true, typescript: true }),
  html: () => html(),
  css: () => css(),
  json: () => json(),
  markdown: () => markdown({ base: markdownLanguage, codeLanguages: [] }),
  python: () => python(),
  xml: () => xml(),
  sql: () => sql(),
  cpp: () => cpp(),
  java: () => java(),
  rust: () => rust(),
  php: () => php(),
  yaml: () => yaml(),
  shell: L(shell), powershell: L(powerShell), go: L(go), ruby: L(ruby), lua: L(lua), swift: L(swift),
  toml: L(toml), ini: L(properties), dockerfile: L(dockerFile), diff: L(diff), csharp: L(csharp),
  kotlin: L(kotlin), dart: L(dart), vb: L(vb), vbscript: L(vbScript), r: L(r), perl: L(perl), latex: L(stex), nginx: L(nginx),
};
export { jsonParseLinter, javascriptLanguage };
