// Offline support for both order pads. After one visit with signal, the app and its data open from the device.
// Pages and data: try the network first so updates arrive, and fall back to the saved copy when there is no signal.
// Fonts: use the saved copy at once and refresh it in the background.
const CACHE = "orderpad-v1";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", event => event.waitUntil(self.clients.claim()));

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const isFont = url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com";
  if (url.origin !== self.location.origin && !isFont) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const saved = await cache.match(req, { ignoreSearch: url.origin === self.location.origin });
    const fromNetwork = fetch(req).then(res => {
      if (res.ok || res.type === "opaque") cache.put(req, res.clone());
      return res;
    });
    if (isFont && saved) { fromNetwork.catch(() => {}); return saved; }
    try { return await fromNetwork; }
    catch (err) { if (saved) return saved; throw err; }
  })());
});
