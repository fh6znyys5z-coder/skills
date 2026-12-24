// PiXeL FIELD Service Worker
// - Uygulama kabuğunu önbelleğe alır (çevrimdışı açılış).
// - API isteklerini ASLA önbelleğe almaz (kişisel veri cihazda kalıcı tutulmaz).
// - Background Sync destekleyen tarayıcılarda kuyruğu arka planda gönderir.
importScripts('/js/queue.js');
const VERSION = 'pxf-v2';
const SHELL = [
  '/', '/index.html', '/css/app.css', '/js/app.js', '/js/core.js', '/js/queue.js', '/js/theme-init.js', '/js/map.js',
  '/js/staff.js', '/js/admin.js', '/js/admin-field.js', '/vendor/leaflet/leaflet.js', '/vendor/leaflet/leaflet.css', '/vendor/icons.svg',
  '/manifest.webmanifest', '/icons/icon.svg', '/icons/icon-192.png'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/')) return;
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).catch(() => caches.match('/index.html')));
    return;
  }
  // Statik dosyalar: önce ağ (güncel sürüm), çevrimdışıysa önbellek.
  e.respondWith(fetch(e.request).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); }
    return res;
  }).catch(() => caches.match(e.request)));
});

self.addEventListener('sync', e => {
  if (e.tag === 'pxf-sync') {
    e.waitUntil(self.PXQueue.flush().then(r => {
      return self.clients.matchAll().then(cs => cs.forEach(c => c.postMessage({ type: 'synced', result: { sent: r.sent, remaining: r.remaining, failed: r.failed.length } })));
    }));
  }
});
