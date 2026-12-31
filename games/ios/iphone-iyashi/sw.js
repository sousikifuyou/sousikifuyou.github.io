/* いやしの小箱 オフライン対応（サービスワーカー）
   ・オンライン時: 公開中のファイルが変わったかを確かめ、変わったときだけ取り直す（cache:'no-cache'。変わっていなければ中身は送られてこない）
   ・オフライン時／通信が遅い時: キャッシュから表示
   ・「更新を確認」（?check が付く）は、公開中の版を知るためのものなので、キャッシュで代わりにしない */
const CACHE = 'iyashi-v1';
const ASSETS = ['./iPhone癒し.html', './apple-touch-icon.png'];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).catch(() => {}));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('iyashi-') && k !== CACHE).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  const key = url.origin + url.pathname; // クエリ・ハッシュは無視して取得・保存
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(key);
    let saved;
    const net = fetch(key, { cache: 'no-cache', credentials: 'same-origin' }).then(res => {
      const tag = res.headers.get('etag');
      if (res.ok && !(tag && tag === cached?.headers.get('etag'))) saved = cache.put(key, res.clone());   // 同じ中身なら書き直さない
      return res;
    });
    e.waitUntil(net.then(() => saved).catch(() => {}));   // 先にキャッシュで表示したときも、保存は最後まで行う
    if (!cached || url.search === '?check') return net;
    // キャッシュがある場合: 4秒以内にネットワークが返らなければキャッシュを使う
    const timeout = new Promise(r => setTimeout(() => r(null), 4000));
    try {
      const res = await Promise.race([net, timeout]);
      return res && res.ok ? res : cached;   // サーバーがエラーを返したときも、保存済みのページを出す
    } catch (err) {
      return cached;
    }
  })());
});
