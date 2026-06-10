import { readFile } from "node:fs/promises";
import test from "node:test";
import assert from "node:assert/strict";

test("PWA shell contains install and personal story sections", async () => {
  const html = await readFile("index.html", "utf8");
  assert.match(html, /Add to Home Screen/);
  assert.match(html, /Germany train/);
  assert.match(html, /WSU beans/);
  assert.match(html, /Our baby coming/);
});

test("weather app calls Open-Meteo and handles geolocation", async () => {
  const js = await readFile("app.js", "utf8");
  assert.match(js, /api\.open-meteo\.com/);
  assert.match(js, /geocoding-api\.open-meteo\.com/);
  assert.match(js, /navigator\.geolocation/);
  assert.match(js, /renderForecast\(demoWeather\(\)\)/);
});

test("manifest is installable as a standalone iPhone home screen app", async () => {
  const manifest = JSON.parse(await readFile("manifest.webmanifest", "utf8"));
  assert.equal(manifest.name, "Amor Forecast");
  assert.equal(manifest.display, "standalone");
  assert.ok(manifest.icons.length >= 2);
});


test("service worker caches the app shell for offline previews", async () => {
  const worker = await readFile("service-worker.js", "utf8");
  assert.match(worker, /CACHE_NAME/);
  assert.match(worker, /index\.html/);
  assert.match(worker, /app\.js/);
  assert.match(worker, /caches\.match\("\.\/index\.html"\)/);
});
