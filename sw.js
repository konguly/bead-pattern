// 拚豆產生器 service worker
// HTML / JS / CSS / JSON：先抓網路，失敗才用快取；字型資料和圖示：先用快取（網址帶版本號）
var CACHE = 'bead-v5';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
function put(req, res) {
  if (res && res.ok) { var c = res.clone(); caches.open(CACHE).then(function (ca) { ca.put(req, c); }); }
  return res;
}
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (/version\.txt$/.test(url.pathname)) return;
  if (/\.(bin|png|ico)$/.test(url.pathname)) {
    e.respondWith(caches.match(req).then(function (r) {
      return r || fetch(req).then(function (res) { return put(req, res); });
    }));
  } else {
    e.respondWith(fetch(req).then(function (res) { return put(req, res); }).catch(function () {
      return caches.match(req, { ignoreSearch: false }).then(function (r) { return r || caches.match('./'); });
    }));
  }
});
