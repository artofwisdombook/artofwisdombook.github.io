// Service worker for /emo/ only. Its scope is this folder; it never touches the rest of the site.
const V = 'emo-v7';
const SHELL = [
  './',
  './index.html',
  './style.css',
  './app.js',
  './senses.js',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './lib/tasks-vision/vision_bundle.mjs',
  './lib/tasks-vision/wasm/vision_wasm_internal.js'
];

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(V).then(c => c.addAll(SHELL).catch(() => {})));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith('emo-') && k !== V).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function isBigAsset(url) {
  return url.indexOf('/models/') !== -1 || url.indexOf('/wasm/') !== -1;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf('/emo/') !== 0) return;

  // pages: network first, so a new build lands; fall back to the cached shell offline
  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req).then(r => {
        const c = r.clone();
        caches.open(V).then(x => x.put(req, c));
        return r;
      }).catch(() => caches.match(req).then(m => m || caches.match('./index.html')))
    );
    return;
  }

  // the wasm and the models are large and never change: cache first
  if (isBigAsset(url.pathname)) {
    e.respondWith(
      caches.match(req).then(m => m || fetch(req).then(r => {
        if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(req, c)); }
        return r;
      }))
    );
    return;
  }

  // code: network first, so a new build is live on the next open, cached copy only offline
  const isCode = /\.(js|css|html|webmanifest)$/.test(url.pathname) || url.pathname.endsWith('/emo/');
  if (isCode) {
    e.respondWith(
      fetch(req, { cache: 'reload' }).then(r => {
        if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(req, c)); }
        return r;
      }).catch(() => caches.match(req))
    );
    return;
  }

  // everything else: serve the cached copy, refresh it in the background
  e.respondWith(
    caches.match(req).then(m => {
      const net = fetch(req).then(r => {
        if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(req, c)); }
        return r;
      }).catch(() => m);
      return m || net;
    })
  );
});
