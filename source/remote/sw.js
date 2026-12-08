'use strict';
// Kuji Desk phone panel service worker (T-030).
// Only the page shell is cached, so the app opens instantly from the home screen and can say
// "連不到" instead of a blank Safari error when the PC or Tailscale is offline.
// /api/* (state, actions, screenshots, taps) is never cached or replayed: it always goes to the network.
const CACHE = 'kuji-panel-v1';
const SHELL = ['/', '/app.js', '/style.css', '/manifest.webmanifest', '/icon-180.png', '/icon-192.png'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== location.origin || !SHELL.includes(url.pathname)) return;
  // Network first: a new version on the PC is used as soon as it is reachable; the cache is only the offline fallback.
  event.respondWith(fetch(event.request).then((response) => {
    if (response.ok) {
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(event.request, copy));
    }
    return response;
  }).catch(() => caches.match(event.request)));
});
