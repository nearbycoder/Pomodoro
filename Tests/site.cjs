// Run with a local Playwright installation. No server or app backend is needed.
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const root = path.join(__dirname, "..");
const url = process.argv[2] || pathToFileURL(path.join(root, "Site/index.html")).href;
const issues = [];
const download = "https://github.com/nearbycoder/Pomodoro/releases/latest/download/Pomodora.dmg";
const oil = "https://nearbycoder.github.io/oil/";
const scenes = fs.readFileSync(path.join(root, "Sources/Mac/Landscapes.oil"), "utf8")
  .split("fn scene_title")[1].split("fn scene_filename")[0].match(/"[^"]+"/g).map(x => x.slice(1,-1));
assert.equal(scenes.length, 18);

(async () => {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const page = await browser.newPage({reducedMotion: "reduce"});
    page.on("pageerror", e => issues.push(e.message));
    page.on("response", r => {if (r.status() >= 400) issues.push(r.url() + " " + r.status())});
    await page.goto(url);
    await page.evaluate(async () => {
      document.querySelectorAll("img").forEach(el => el.loading = "eager");
      await Promise.all([...document.images].map(image => image.decode()));
      await document.fonts.ready;
    });
    for (const width of [280,320,375,390,430,650,760,768,820,930,931,1024,1140,1280,1440,1680,1920]) {
      await page.setViewportSize({width, height: 880});
      const measured = await page.evaluate(() => {
        const bounds = s => document.querySelector(s).getBoundingClientRect();
        return [document.documentElement.scrollWidth, bounds(".download").right,
                bounds(".built").right, bounds(".picker").right, bounds(".preview").right];
      });
      assert.ok(measured.every(v => v <= width+1), width + "px overflow " + measured);
    }
    await page.setViewportSize({width: 1280, height: 960});
    assert.deepEqual(await page.locator(".download").evaluateAll(a => a.map(el => el.href)), [download,download]);
    assert.equal(await page.locator(".verify").getAttribute("href"), "https://github.com/nearbycoder/Pomodoro/blob/main/Docs/Verify.md");
    assert.equal(await page.locator("a[href='" + oil + "'] img").count(), 2);
    assert.equal(await page.locator("a[href='https://nearbycoder.github.io/crude/']").count(), 1);
    await page.locator("[data-step='-1']").click();
    assert.equal(await page.locator("#hero-name").innerText(), scenes[17]);
    await page.locator("[data-step='1']").click();
    assert.equal(await page.locator("#hero-name").innerText(), scenes[0]);
    const waitForPreview = async () => {
      await page.waitForFunction(() => !document.querySelector(".stage").hasAttribute("aria-busy"));
      await page.evaluate(() => Promise.all(["#sample","#hero-screen","#wallpaper"].map(s => document.querySelector(s).decode())));
    };
    assert.deepEqual(await page.locator(".tiles button").evaluateAll(nodes => nodes.map(e => e.title)), scenes);
    for (const mode of ["desk","menu","mini"]) {
      await page.locator("button[data-mode='"+mode+"']").click();
      await waitForPreview();
      for (let i=0; i<scenes.length; i++) {
        await page.locator(".tiles button").nth(i).click();
        await waitForPreview();
        assert.equal(await page.locator("#current-name").textContent(), scenes[i]);
        const name = mode + "-" + String(i+1).padStart(2,"0") + ".webp";
        assert.ok((await page.locator("#sample").getAttribute("src")).endsWith(name));
        assert.equal(await page.locator(".tiles button[aria-pressed='true']").count(), 1);
      }
    }
    const seen = new Set();
    for (let i = 0; i < 18; i++) {
      await page.locator(".random").click();
      seen.add(await page.locator("#current-name").textContent());
    }
    assert.equal(seen.size, 18);
    await page.setViewportSize({width: 390, height: 844});
    await page.locator(".tiles button").nth(0).focus();
    await page.keyboard.press("ArrowLeft");
    await waitForPreview();
    assert.equal(await page.locator("#current-name").textContent(), scenes[17]);
    assert.deepEqual(issues, []);
    console.log("OK 17 viewport widths, both download links, Oil and Crude, all 54 native captures, shuffle and keyboard navigation");
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
