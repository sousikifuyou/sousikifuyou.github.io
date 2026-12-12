// 簡単な Git（isomorphic-git）の入口。npm run bundle-git → git/isomorphic-git.min.js（window.IsoGit）
// HTML には埋め込まず、初めて Git を使うときに読み込む
import { Buffer } from 'buffer';
if (!globalThis.Buffer) globalThis.Buffer = Buffer;
export * from 'isomorphic-git';
