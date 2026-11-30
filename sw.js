// Offline-Speicher für den Schaukasten.
// Seite + Schrift: sofort aus dem Speicher, im Hintergrund auffrischen.
// Karten (json): erst Netz, sonst Speicher. Bilder: Speicher zuerst (die Seite legt sie vorab hinein).
const SEITE = "schaukasten-seite-2";
const BILDER = "schaukasten-bilder";
const GRUNDLAGE = ["./", "index.html", "schrift/kartendruck.woff2", "schrift/hand.woff2", "manifest.webmanifest", "apple-touch-icon.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(SEITE).then(c => c.addAll(GRUNDLAGE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(l => Promise.all(l.filter(n => n !== SEITE && n !== BILDER).map(n => caches.delete(n))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;

  if (url.pathname.includes("/bilder/")) {
    e.respondWith(caches.open(BILDER).then(async c => {
      const da = await c.match(e.request);
      if (da) return da;
      const r = await fetch(e.request);
      if (r.ok) c.put(e.request, r.clone());
      return r;
    }));
    return;
  }

  if (url.pathname.endsWith(".json")) {
    e.respondWith(fetch(e.request).then(r => {
      if (r.ok) { const k = r.clone(); caches.open(SEITE).then(c => c.put(url.pathname, k)); }
      return r;
    }).catch(() => caches.match(url.pathname)));
    return;
  }

  e.respondWith(caches.open(SEITE).then(async c => {
    const da = await c.match(e.request, { ignoreSearch: true });
    const frisch = fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => da);
    return da || frisch;
  }));
});
