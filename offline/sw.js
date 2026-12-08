// Offline cache for the in-browser (stlite) build of «المناقشة البيانية للدوال».
// After the first visit everything (Python runtime, maths libraries, app files) is served from this cache.
const CACHE = 'graph-offline-202612081955';
const CDN = ['cdn.jsdelivr.net', 'pypi.org', 'files.pythonhosted.org', 'fonts.googleapis.com', 'fonts.gstatic.com'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', './index.html', 'https://cdn.jsdelivr.net/npm/@stlite/browser@1.12.3/build/stlite.css', 'https://cdn.jsdelivr.net/npm/@stlite/browser@1.12.3/build/stlite.js']))); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('graph-offline-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
async function cacheFirst(req) {
  const c = await caches.open(CACHE);
  const hit = await c.match(req, { ignoreVary: true });
  if (hit) return hit;
  const res = await fetch(req);
  if (res && (res.ok || res.type === 'opaque')) c.put(req, res.clone());
  return res;
}
async function networkFirst(req) {          // app files: fresh when online, cached copy when offline
  const c = await caches.open(CACHE);
  try {
    const res = await fetch(req);
    if (res && res.ok) c.put(req, res.clone());
    return res;
  } catch (e) {
    const hit = await c.match(req, { ignoreSearch: true });
    if (hit) return hit;
    throw e;
  }
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.hostname === 'stlite.invalid') return;
  if (CDN.includes(u.hostname)) { e.respondWith(cacheFirst(req)); return; }
  if (u.origin === self.location.origin) { e.respondWith(networkFirst(req)); return; }
});
