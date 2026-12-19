// Çevrimdışı mod: sayfalar önce ağdan, ağ yoksa önbellekten gelir; yazı tipleri ve ikonlar önce önbellekten.
// Offline mode: pages come from the network first and from the cache when offline; fonts and icons cache first.
// Yazı tipi ya da ikon değişince V'yi artır / bump V when a font or icon changes.
const V = "ai-2026-12-19-2";
const CORE = [
  "/",
  "/yazilar/bu-site-nasil-korunuyor/",
  "/tesekkurler/",
  "/simdi/",
  "/fonts/inter-latin.woff2",
  "/fonts/inter-latin-ext.woff2",
  "/fonts/sora-latin.woff2",
  "/fonts/sora-latin-ext.woff2",
  "/favicon.svg",
  "/icon-192.png"
];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== V).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.mode === "navigate") {
    e.respondWith(fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(V).then(c => c.put(req, copy)); }
      return res;
    }).catch(async () => {
      const hit = await caches.match(req, { ignoreSearch: true });
      if (hit) return hit;
      if (url.pathname !== "/" && await caches.match("/")) return Response.redirect("/", 302);
      return new Response("Çevrimdışısın. / You are offline.", { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" } });
    }));
    return;
  }
  if (!/\.(woff2|png|svg|ico|jpg|webmanifest)$/.test(url.pathname)) return;
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
    if (res.ok && res.type === "basic") { const copy = res.clone(); caches.open(V).then(c => c.put(req, copy)); }
    return res;
  })));
});
