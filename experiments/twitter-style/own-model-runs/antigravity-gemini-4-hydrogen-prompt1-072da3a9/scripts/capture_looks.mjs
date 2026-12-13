import path from "node:path";
import { chromium } from "playwright";

const WORKDIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const DIST_URL = "file://" + path.join(WORKDIR, "dist", "index.html");
const CHROME_PATH = "/home/o/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome";

async function capture(dpr, outFile) {
  const browser = await chromium.launch({
    executablePath: CHROME_PATH,
    headless: true,
    args: [
      "--no-sandbox",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--use-gl=angle",
      "--use-angle=swiftshader-webgl",
      "--enable-unsafe-swiftshader"
    ]
  });
  const context = await browser.newContext({
    viewport: { width: 1535, height: 1024 },
    deviceScaleFactor: dpr
  });
  const page = await context.newPage();
  const errors = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push("console.error: " + msg.text());
  });
  page.on("pageerror", (err) => errors.push("pageerror: " + err.message));

  await page.goto(DIST_URL, { waitUntil: "load" });
  await page.waitForFunction(() => Boolean(window.__AERO_ENGINE__ && window.__AERO_BG__.texture));
  await page.waitForTimeout(350);

  const webglInfo = await page.evaluate(() => {
    const c = document.getElementById("aero-canvas");
    const gl = c.getContext("webgl2");
    return {
      isWebGL2: Boolean(gl),
      renderer: gl ? gl.getParameter(gl.RENDERER) : null,
      w: c.width,
      h: c.height
    };
  });

  await page.screenshot({ path: outFile });
  await browser.close();
  console.log(`Captured ${outFile} (dpr=${dpr}):`, JSON.stringify(webglInfo), "errors:", errors.length);
  if (errors.length) {
    console.error(errors.join("\n"));
    process.exitCode = 1;
  }
}

await capture(1, path.join(WORKDIR, "renders", "out_dpr1.png"));
await capture(2, path.join(WORKDIR, "renders", "out_dpr2.png"));
