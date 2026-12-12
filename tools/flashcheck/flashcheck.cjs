/*
 * Does a page flash the wrong look while it loads?
 *
 * For each address, with the system set to dark and then to light and nothing stored, this opens the page in
 * headless Chromium and, for the first two seconds, takes a thin screenshot strip down the left edge of the
 * window, again and again. The strip's median brightness says whether the page looks light or dark right now.
 * A page that goes from one side to the other while loading is a flash.
 *
 * It looks at real pixels, so it does not matter how the page makes its ground (a plain colour, color-mix,
 * a gradient, an image). If it cannot take enough samples to judge, it says "could not read". It never says "ok"
 * for a page it could not read.
 *
 * Playwright is not bundled. Run from a folder that has it installed, or point NODE_PATH at its node_modules:
 *   NODE_PATH=/path/to/node_modules node flashcheck.cjs urls.txt
 *
 * Results: "ok", "FLASH" or "could not read" for each address.
 */
const fs = require("node:fs");
const { chromium } = require("playwright");

const WINDOW_MS = 2200; // how long to watch after the page starts to load
const MIN_SAMPLES = 4;  // fewer good samples than this and we cannot judge

// Turn a PNG strip into one median brightness, using a blank page (it has no security rules to get in the way).
async function brightness(decoder, png) {
  return decoder.evaluate(async (b64) => {
    const img = new Image();
    img.src = "data:image/png;base64," + b64;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = img.width; c.height = img.height;
    const x = c.getContext("2d"); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data;
    const v = [];
    for (let i = 0; i < d.length; i += 4) v.push((0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255);
    v.sort((a, b) => a - b);
    return v[Math.floor(v.length / 2)];
  }, png.toString("base64"));
}

async function watch(browser, url, scheme) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: scheme });
  const decoder = await context.newPage();
  await decoder.goto("about:blank");
  const page = await context.newPage();
  await page.bringToFront().catch(() => {});
  const sides = [];
  const started = Date.now();
  let note = "";
  const nav = page.goto(url, { waitUntil: "load", timeout: 30000 }).catch(() => { note = " (slow)"; });
  while (Date.now() - started < WINDOW_MS) {
    try {
      const png = await page.screenshot({ clip: { x: 0, y: 0, width: 8, height: 800 }, timeout: 5000 });
      const v = await brightness(decoder, png);
      sides.push(v > 0.5 ? "light" : "dark");
    } catch (e) { /* mid-navigation: no sample this time */ }
  }
  await nav;
  const seq = sides.filter((s, i) => i === 0 || s !== sides[i - 1]);
  await context.close();
  return { samples: sides.length, seq, note };
}

(async () => {
  const urls = fs.readFileSync(process.argv[2], "utf8").split("\n").map((s) => s.trim()).filter((s) => s && !s.startsWith("#"));
  const browser = await chromium.launch();
  for (const url of urls) {
    const parts = []; let flash = false, unread = false;
    for (const scheme of ["dark", "light"]) {
      const r = await watch(browser, url, scheme);
      if (r.samples < MIN_SAMPLES) { unread = true; parts.push(`${scheme}: could not read (${r.samples} samples)${r.note}`); continue; }
      if (r.seq.length > 1) flash = true;
      parts.push(`${scheme}: ${r.seq.join(" > ")} (${r.samples} samples)${r.note}`);
    }
    const verdict = flash ? "FLASH         " : unread ? "could not read" : "ok            ";
    console.log(`${verdict}  ${url}\n                ${parts.join("   |   ")}`);
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
