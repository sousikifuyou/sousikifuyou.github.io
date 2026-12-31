/* Python 学習ノート オフライン対応（サービスワーカー）
   ・画面（HTML など）：ネットワーク優先で最新を取り、オフライン・通信が遅い時（4秒）はキャッシュから表示
   ・Python の本体（lib/pyodide/、約13MB）：版ごとに変わらないので、キャッシュ優先（初めて使う時だけダウンロード）
     Pyodide の版を上げたら PY_CACHE の名前も変える */
const APP_CACHE = 'pygaku-app-v1';
const PY_CACHE = 'pygaku-py-314.0.8';
const ASSETS = ['./iPhonePython学習.html', './apple-touch-icon.png', './py-worker.js', './lib/qrcode.min.js', './lib/jsqr.min.js'];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(APP_CACHE).then(c => c.addAll(ASSETS)).catch(() => {}));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('pygaku-') && k !== APP_CACHE && k !== PY_CACHE).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  const key = url.origin + url.pathname; // クエリ・ハッシュは無視して保存
  if (url.pathname.includes('/lib/pyodide/')) {
    e.respondWith((async () => {
      const cache = await caches.open(PY_CACHE);
      const hit = await cache.match(key);
      if (hit) return hit;
      const res = await fetch(url.href, { credentials: 'same-origin' });
      if (res && res.ok) cache.put(key, res.clone());
      return res;
    })());
    return;
  }
  e.respondWith((async () => {
    const cache = await caches.open(APP_CACHE);
    const cached = await cache.match(key);
    const net = fetch(url.href, { cache: 'no-store', credentials: 'same-origin' }).then(res => {
      if (res && res.ok) cache.put(key, res.clone());
      return res;
    });
    // 「更新を確認」（?check=…）は公開中の版を知るためのものなので、キャッシュで代わりにしない
    if (!cached || url.searchParams.has('check')) return net;
    const timeout = new Promise(r => setTimeout(() => r(null), 4000));
    try {
      const res = await Promise.race([net, timeout]);
      return res && res.ok ? res : cached;   // サーバーがエラーを返したときも、保存済みのページを出す
    } catch (err) {
      return cached;
    }
  })());
});
