/* Service worker de The Black Beast : installation iPhone/Android et mode hors ligne. */
const CACHE = 'blackbeast-v1.5.3';
const SHELL = [
  '/mobile/',
  '/mobile/index.html',
  '/mobile/css/app.css',
  '/mobile/js/app.js',
  '/mobile/js/data.js',
  '/mobile/js/engine.js',
  '/mobile/js/french.js',
  '/mobile/js/icons.js',
  '/mobile/js/annotate.js',
  '/mobile/manifest.webmanifest',
  '/mobile/assets/icon-192.png',
  '/mobile/assets/icon-512.png',
  '/mobile/version.json'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/') ||
      url.pathname.endsWith('/version.json') ||
      url.pathname.endsWith('/mobile/') ||
      url.pathname.endsWith('/index.html')) {
    // Réseau prioritaire : la version affichée doit toujours être la plus récente.
    event.respondWith(
      fetch(event.request).then(response => {
        if (response && response.status === 200) {
          const copy = response.clone();
          caches.open(CACHE).then(c => c.put(event.request, copy));
        }
        return response;
      }).catch(() => caches.match(event.request))
    );
    return;
  }
  event.respondWith(
    caches.match(event.request).then(cached => {
      const network = fetch(event.request).then(response => {
        if (response && response.status === 200) {
          const copy = response.clone();
          caches.open(CACHE).then(c => c.put(event.request, copy));
        }
        return response;
      }).catch(() => cached);
      return cached || network;
    })
  );
});
