import { defineConfig, type Plugin } from "vite";
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, relative } from "node:path";
import { Script } from "node:vm";

/**
 * Writes dist/sw.js: a tiny service worker that precaches every built file
 * (code, pictures, voice) so the game works fully offline after the first load.
 */
function offlinePrecache(): Plugin {
  return {
    name: "offline-precache",
    apply: "build",
    closeBundle() {
      const dist = join(process.cwd(), "dist");
      const files: string[] = [];
      const walk = (dir: string) => {
        for (const name of readdirSync(dir)) {
          const p = join(dir, name);
          if (statSync(p).isDirectory()) walk(p);
          else files.push(relative(dist, p).split("\\").join("/"));
        }
      };
      walk(dist);
      const urls = files.filter((f) => f !== "sw.js" && !f.endsWith("index.json") && f !== "CREDITS.txt" && !f.startsWith("voice-test/") && !/^assets\/film\/.*\.(mp4|webm|json)$/.test(f)).sort();
      const hash = createHash("sha256");
      for (const f of urls) hash.update(f).update(readFileSync(join(dist, f)));
      const version = hash.digest("hex").slice(0, 12);
      const list = ["./", ...urls.filter((u) => u !== "index.html").map((u) => "./" + u)];
      const sw = `// generated at build time
const CACHE = "ktrain-v2-${version}";
const URLS = ${JSON.stringify(list)};
self.addEventListener("install", (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    // add in small batches so one slow file does not stall everything
    for (let i = 0; i < URLS.length; i += 8) await c.addAll(URLS.slice(i, i + 8));
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener("message", (e) => {
  if (e.data === "version") e.source && e.source.postMessage({ version: CACHE, count: URLS.length });
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  // films are long and are asked for in pieces: the browser does that better by itself
  if (/\\/assets\\/film\\/.*\\.(mp4|webm)$/.test(new URL(req.url).pathname)) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const url = new URL(req.url);
    // the page itself comes fresh from the network, so a new version is seen at once; without a network, from the cache
    if (req.mode === "navigate") {
      const fresh = await Promise.race([fetch(req).catch(() => null), new Promise((r) => setTimeout(r, 3000, null))]);
      if (fresh && fresh.ok) return fresh;
    }
    const key = req.mode === "navigate" ? "./" : req;
    const hit = await c.match(key, { ignoreSearch: url.pathname.endsWith("/") });
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res.ok && url.pathname.includes("/assets/")) c.put(req, res.clone());
      return res;
    } catch (err) {
      if (req.mode === "navigate") { const idx = await c.match("./"); if (idx) return idx; }
      throw err;
    }
  })());
});
`;
      new Script(sw); // a slip in this text would quietly take the offline mode away
      writeFileSync(join(dist, "sw.js"), sw);
      console.log(`[offline-precache] ${list.length} files, cache ${version}`);
    },
  };
}

export default defineConfig({
  define: { __BUILT__: JSON.stringify(new Date().toISOString().slice(0, 16)) },
  base: "./",
  build: { target: "es2022", rollupOptions: { input: ["index.html", "demo.html"] }, assetsInlineLimit: 0, chunkSizeWarningLimit: 800 },
  // two pages: the game as it is, and the demo of the platformer
  appType: "mpa",
  plugins: [offlinePrecache()],
});
