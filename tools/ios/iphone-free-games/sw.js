/* 無料ゲーム オフライン対応（サービスワーカー）
   ・オンライン時: 常にネットワークから最新を取得し、キャッシュも更新（ネットワーク優先）
   ・オフライン時／通信が遅い時（4秒）: キャッシュから表示
   ・ゲームの画像（Epic・Steam のサイト）はキャッシュしない */
const CACHE = 'freegames-v2';
const ASSETS = ['./iPhone無料ゲーム.html', './apple-touch-icon.png', './free-games.json', './lib/qrcode.min.js', './lib/jsqr.min.js'];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).catch(() => {}));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('freegames-') && k !== CACHE).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  const key = url.origin + url.pathname; // クエリ・ハッシュは無視して保存
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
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
