// Offline cache for the flashcard app.
// First visit stores these files on the phone; after that the app opens with no connection.
// Bump VERSION whenever the app changes so phones pick up the new copy.
const VERSION = "flashcards-v44";
// Clips live in their own cache, kept across app versions, so an update does not download them all again.
const AUDIO_CACHE = "flash-audio-v1";
const FILES = ["./", "./index.html", "./fsrs.js", "./audio.js", "./sets.js", "./fixed.js", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== AUDIO_CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Network first (so updates arrive when online), cached copy when offline.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  // clips never change under the same name: cached copy first
  if (new URL(e.request.url).pathname.includes("/audio/")) {
    e.respondWith(caches.open(AUDIO_CACHE).then(c => c.match(e.request, { ignoreSearch: true }).then(hit => hit || fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }))));
    return;
  }
  e.respondWith(
    fetch(e.request)
      .then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match("./index.html")))
  );
});
