/*
 * Does a page flash the wrong look while it loads?
 *
 * For each address, with the system set to dark and then to light and nothing stored, this opens the page in
 * headless Chromium and records every frame the browser draws while the page loads (Chrome's screencast). For each
 * frame it works out whether the left edge of the window looks light or dark. A page that goes from one side to the
 * other while loading is a flash.
 *
 * It looks at real pixels, so it does not matter how the page makes its ground (a plain colour, color-mix, a
 * gradient, an image). Recording drawn frames, rather than asking for screenshots, also works on heavy pages (3D,
 * big canvases) that are too busy to answer a screenshot in time.
 *
 * If it cannot decode a single frame of a page, it says "could not read". It never says "ok" for a page it could not
 * read.
 *
 * Playwright is not bundled. Run from a folder that has it installed, or point NODE_PATH at its node_modules:
 *   NODE_PATH=/path/to/node_modules node flashcheck.cjs urls.txt
 *
 * Results: "ok", "FLASH" or "could not read" for each address, with what was seen and when (seconds from the start).
 */
const fs = require("node:fs");
const { chromium } = require("playwright");

const AFTER_LOAD_MS = 1800; // keep watching this long after the page says it has loaded
const MIN_WATCH_MS = 3000;  // and never watch for less than this
const MAX_WATCH_MS = 20000; // a page that is still not loaded by now is judged on what it showed

// Turn the recorded frames into one median brightness each, in a blank page (no security rules to get in the way).
async function brightnessOf(decoder, frames) {
  return decoder.evaluate(async (list) => {
    const out = [];
    for (const b64 of list) {
      try {
        const img = new Image();
        img.src = "data:image/jpeg;base64," + b64;
        await img.decode();
        const w = Math.max(2, Math.round(img.width * 0.06));
        const c = document.createElement("canvas");
        c.width = w; c.height = img.height;
        const x = c.getContext("2d"); x.drawImage(img, 0, 0, w, img.height, 0, 0, w, img.height);
        const d = x.getImageData(0, 0, c.width, c.height).data;
        const v = [];
        for (let i = 0; i < d.length; i += 4) v.push((0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255);
        v.sort((a, b) => a - b);
        out.push(v[Math.floor(v.length / 2)]);
      } catch (e) { out.push(null); }
    }
    return out;
  }, frames);
}

async function watch(browser, url, scheme) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: scheme });
  const decoder = await context.newPage();
  await decoder.goto("about:blank");
  const page = await context.newPage();
  // Note when the page first paints anything, so the blank frame every browser shows before that is not counted.
  await page.addInitScript(() => {
    window.__paint = [];
    try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__paint.push(performance.timeOrigin + e.startTime); }).observe({ type: "paint", buffered: true }); } catch (e) {}
  });
  const cdp = await context.newCDPSession(page);
  const frames = []; // { t (seconds since start), data }
  let t0 = Date.now();
  cdp.on("Page.screencastFrame", (f) => {
    cdp.send("Page.screencastFrameAck", { sessionId: f.sessionId }).catch(() => {});
    const t = f.metadata && f.metadata.timestamp ? f.metadata.timestamp * 1000 : Date.now();
    if (t >= t0) frames.push({ t: (t - t0) / 1000, data: f.data }); // frames of the blank start page are ignored
  });
  await cdp.send("Page.startScreencast", { format: "jpeg", quality: 60, maxWidth: 400, maxHeight: 250, everyNthFrame: 1 });
  let note = "", loaded = false, loadedAt = 0;
  t0 = Date.now();
  const nav = page.goto(url, { waitUntil: "load", timeout: MAX_WATCH_MS }).then(() => { loaded = true; loadedAt = Date.now(); })
    .catch(() => { note = " (slow)"; loadedAt = Date.now(); loaded = true; });
  while (true) {
    await new Promise((r) => setTimeout(r, 100));
    const el = Date.now() - t0;
    if (el >= MAX_WATCH_MS) break;
    if (loaded && el >= MIN_WATCH_MS && Date.now() - loadedAt >= AFTER_LOAD_MS) break;
  }
  let settled = null;
  try {
    const shot = await cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 60, clip: { x: 0, y: 0, width: 1280, height: 800, scale: 0.3 } });
    settled = shot.data;
  } catch (e) { /* too busy to answer */ }
  await cdp.send("Page.stopScreencast").catch(() => {});
  await nav;
  let paintAt = null;
  try {
    const p = await Promise.race([page.evaluate(() => window.__paint || []), new Promise((r) => setTimeout(() => r(null), 3000))]);
    if (p && p.length) paintAt = (Math.min(...p) - t0) / 1000;
  } catch (e) { /* no answer */ }
  // Thin the list if a busy page drew hundreds of frames: keep every k-th, and always the first and last few.
  let kept = paintAt === null ? frames : frames.filter((f) => f.t >= paintAt - 0.06);
  if (settled) kept = kept.concat([{ t: (Date.now() - t0) / 1000, data: settled, settled: true }]);
  let use = kept;
  if (kept.length > 240) { const k = Math.ceil(kept.length / 240); use = kept.filter((f, i) => i % k === 0 || i < 5 || i >= kept.length - 5); }
  const lum = await brightnessOf(decoder, use.map((f) => f.data)).catch(() => []);
  const read = use.map((f, i) => ({ t: f.t, settled: !!f.settled, side: lum[i] === null || lum[i] === undefined ? null : lum[i] > 0.5 ? "light" : "dark" })).filter((r) => r.side);
  const seq = read.filter((r, i) => i === 0 || r.side !== read[i - 1].side);
  await context.close();
  const drawn = read.filter((r) => !r.settled);
  return { frames: frames.length, read: read.length, drawn: drawn.length, settledSide: (read.find((r) => r.settled) || {}).side, seq, note };
}

(async () => {
  const urls = fs.readFileSync(process.argv[2], "utf8").split("\n").map((s) => s.trim()).filter((s) => s && !s.startsWith("#"));
  const browser = await chromium.launch();
  for (const url of urls) {
    const parts = []; let flash = false, unread = false;
    for (const scheme of ["dark", "light"]) {
      let r = await watch(browser, url, scheme);
      if (r.drawn < 1) r = await watch(browser, url, scheme); // one more try: a busy start can drop every frame
      if (r.drawn < 1) { unread = true; parts.push(`${scheme}: could not read (${r.frames} frames drawn${r.settledSide ? "; the settled look was " + r.settledSide : ""})${r.note}`); continue; }
      if (r.seq.length > 1) flash = true;
      parts.push(`${scheme}: ${r.seq.map((s) => `${s.side}@${s.t.toFixed(1)}s`).join(" > ")} (${r.frames} frames)${r.note}`);
    }
    const verdict = flash ? "FLASH         " : unread ? "could not read" : "ok            ";
    console.log(`${verdict}  ${url}\n                ${parts.join("   |   ")}`);
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
