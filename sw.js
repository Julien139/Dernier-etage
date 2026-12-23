// Hors ligne : le jeu est mis en cache ; en ligne, la page est toujours reprise à jour.
const V = 'dernier-etage-v4';
const FILES = ['./', 'three.min.js', 'GLTFLoader.js', 'modeles.glb', 'odile.glb', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'fonts/federo-latin-400-normal.woff2', 'fonts/figtree-latin-400-normal.woff2', 'fonts/figtree-latin-600-normal.woff2', 'fonts/figtree-latin-800-normal.woff2'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('dernier-etage-') && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then(r => { if (r.ok) { const k = r.clone(); caches.open(V).then(c => c.put('./', k)); } return r; }).catch(() => caches.open(V).then(c => c.match('./'))));
    return;
  }
  e.respondWith(caches.open(V).then(c => c.match(e.request)).then(m => m || fetch(e.request)));
});
