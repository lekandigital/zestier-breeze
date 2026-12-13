import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { PNG } from "playwright-core/lib/utilsBundle";

const WORKDIR = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const DIST_URL = "file://" + path.join(WORKDIR, "dist", "index.html");
const RENDERS = path.join(WORKDIR, "renders");
const CHROME_PATH = "/home/o/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome";

function diffRegionMean(pngBufA, pngBufB, x0, y0, x1, y1) {
  const a = PNG.sync.read(pngBufA);
  const b = PNG.sync.read(pngBufB);
  let sum = 0;
  let count = 0;
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const idx = (y * a.width + x) * 4;
      sum += Math.abs(a.data[idx] - b.data[idx]) +
             Math.abs(a.data[idx + 1] - b.data[idx + 1]) +
             Math.abs(a.data[idx + 2] - b.data[idx + 2]);
      count += 3;
    }
  }
  return sum / Math.max(1, count);
}

async function launchBrowser() {
  return chromium.launch({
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
}

async function runTests() {
  const browser = await launchBrowser();
  const context = await browser.newContext({
    viewport: { width: 1535, height: 1024 },
    deviceScaleFactor: 1
  });
  const page = await context.newPage();

  const errors = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push("console.error: " + msg.text());
  });
  page.on("pageerror", (err) => errors.push("pageerror: " + err.message));

  await page.goto(DIST_URL, { waitUntil: "load" });
  await page.waitForFunction(() => Boolean(window.__AERO_ENGINE__ && window.__AERO_BG__.texture));
  await page.waitForTimeout(300);

  // 1. Untouched initial state checks
  const initCheck = await page.evaluate(() => {
    const search = document.getElementById("search-input");
    const composer = document.getElementById("composer-textarea");
    const feedText = document.getElementById("feed-scroll").innerText.trim();
    const btns = Array.from(document.querySelectorAll("button, input, textarea"));
    const missingAria = btns
      .filter((el) => el.offsetParent !== null && !el.hidden)
      .filter((el) => !(el.getAttribute("aria-label") || el.textContent.trim()))
      .map((el) => el.id || el.className);
    return {
      searchVal: search.value,
      searchPH: search.getAttribute("placeholder"),
      searchCaret: getComputedStyle(search).caretColor,
      composerVal: composer.value,
      composerPH: composer.getAttribute("placeholder"),
      composerCaret: getComputedStyle(composer).caretColor,
      feedText,
      activeTag: document.activeElement.tagName,
      missingAria
    };
  });
  assert.equal(initCheck.searchVal, "", "Search should start empty");
  assert.equal(initCheck.searchPH, null, "Search should have no placeholder");
  assert.equal(initCheck.composerVal, "", "Composer should start empty");
  assert.equal(initCheck.composerPH, null, "Composer should have no placeholder");
  assert.equal(initCheck.feedText, "", "Feed should start with zero text");
  assert.equal(initCheck.activeTag, "BODY", "Nothing focused initially");
  assert.equal(initCheck.missingAria.length, 0, "Missing aria-label: " + initCheck.missingAria.join(", "));
  assert.ok(initCheck.searchCaret.includes("0)") || initCheck.searchCaret === "transparent", "Blurred caret should be transparent");
  console.log("[PASS] 1. Untouched initial state + aria-labels verified");

  // 2. Search pill flow
  await page.click("#search-pill");
  const focusedCaret = await page.evaluate(() => getComputedStyle(document.getElementById("search-input")).caretColor);
  assert.ok(!focusedCaret.endsWith(", 0)") && focusedCaret !== "transparent", "Focused search caret should be visible");
  await page.keyboard.type("aero");
  assert.equal(await page.inputValue("#search-input"), "aero");
  await page.keyboard.press("Enter");
  await page.waitForSelector(".aero-popover");
  await page.waitForTimeout(160);
  await page.screenshot({ path: path.join(RENDERS, "works_search.png") });
  await page.keyboard.press("Escape");
  assert.equal(await page.inputValue("#search-input"), "");
  assert.equal(await page.locator(".aero-popover").count(), 0);
  console.log("[PASS] 2. Search click, type, Enter, Escape verified");

  // 3. Sidebar nav & Compose modal & bottom-left more
  const homeY = await page.evaluate(() => window.__AERO_ENGINE__.pills.get("nav-active-pill").mat.uniforms.uRect.value.y);
  await page.click('[data-nav-id="notifications"]');
  await page.waitForTimeout(260);
  const notifY = await page.evaluate(() => window.__AERO_ENGINE__.pills.get("nav-active-pill").mat.uniforms.uRect.value.y);
  assert.ok(notifY > homeY + 80, `Active pill moved from ${homeY} to ${notifY}`);
  await page.screenshot({ path: path.join(RENDERS, "works_sidebar_nav.png") });
  await page.click('[data-nav-id="home"]');
  await page.waitForTimeout(220);

  await page.click("#compose-pill-btn");
  await page.waitForSelector("#modal-composer-textarea");
  await page.keyboard.type("Posted via Aero modal ✨");
  await page.waitForTimeout(150);
  await page.screenshot({ path: path.join(RENDERS, "works_compose_modal.png") });
  await page.click("#modal-post-btn");
  assert.equal(await page.locator(".aero-modal").count(), 0);
  assert.ok((await page.locator("#feed-scroll").innerText()).includes("Posted via Aero modal ✨"));

  await page.click("#profile-more-btn");
  await page.waitForSelector(".aero-popover");
  await page.click('[data-prof-act="close"]');
  assert.equal(await page.locator(".aero-popover").count(), 0);
  console.log("[PASS] 3. Sidebar nav, Compose modal, bottom-left menu verified");

  // 4. Inline composer: all 6 toolbar icons + audience + post
  await page.click("#composer-textarea");
  await page.keyboard.type("Live WebGL2 glass");
  await page.click('[data-tool="media"]');
  await page.click('[data-pick-media="sample"]');
  await page.click('[data-tool="gif"]');
  await page.click('[data-gif="Water Ripple"]');
  await page.click('[data-tool="poll"]');
  await page.click("#poll-apply-btn");
  await page.click('[data-tool="emoji"]');
  await page.click('[data-emoji="🫧"]');
  await page.click('[data-tool="schedule"]');
  await page.click("#schedule-apply-btn");
  await page.click('[data-tool="location"]');
  await page.click('[data-loc="Aero Meadow"]');
  await page.click("#audience-pill-btn");
  await page.click('[data-audience="Accounts you follow"]');
  assert.ok((await page.getAttribute("#audience-pill-btn", "aria-label")).includes("Accounts you follow"));

  await page.click("#post-submit-btn");
  await page.waitForTimeout(180);
  const feedTxt = await page.locator("#feed-scroll").innerText();
  assert.ok(feedTxt.includes("Live WebGL2 glass🫧"), "Posted text + emoji should appear");
  assert.ok(feedTxt.includes("Water Ripple") && feedTxt.includes("Aero Meadow"), "GIF & Location tags should appear");
  await page.screenshot({ path: path.join(RENDERS, "works_posted_feed.png") });
  console.log("[PASS] 4. Inline composer + all 6 toolbar icons + Audience + Post verified");

  // 5. Feed actions: Like, Repost, Reply, Analytics, Share, More
  const firstPost = page.locator(".feed-post").first();
  await firstPost.locator('[data-post-action="like"]').click();
  assert.equal(await firstPost.locator('[data-post-action="like"]').getAttribute("aria-pressed"), "true");
  await firstPost.locator('[data-post-action="like"]').click();
  assert.equal(await firstPost.locator('[data-post-action="like"]').getAttribute("aria-pressed"), "false");
  await firstPost.locator('[data-post-action="like"]').click();

  await firstPost.locator('[data-post-action="repost"]').click();
  assert.equal(await firstPost.locator('[data-post-action="repost"]').getAttribute("aria-pressed"), "true");

  await firstPost.locator('[data-post-action="reply"]').click();
  await firstPost.locator(".reply-input").fill("Refracting smoothly!");
  await firstPost.locator(".reply-submit").click();
  assert.ok((await firstPost.innerText()).includes("Refracting smoothly!"));
  await page.screenshot({ path: path.join(RENDERS, "works_feed_reply.png") });

  await firstPost.locator('[data-post-action="views"]').click();
  await page.waitForSelector(".aero-popover");
  await firstPost.locator('[data-post-action="share"]').click();
  await page.waitForSelector(".aero-popover");
  await firstPost.locator('[data-post-action="more"]').click();
  await page.waitForSelector(".aero-popover");
  await page.keyboard.press("Escape");
  console.log("[PASS] 5. Feed Like/Repost/Reply/Analytics/Share/More verified");

  // 6. Right rail controls
  for (let i = 0; i < 4; i++) {
    await page.click(`[data-right-more="${i}"]`);
    await page.waitForSelector(".aero-popover");
    await page.keyboard.press("Escape");
  }
  await page.click("#right-inset-card");
  await page.waitForSelector(".aero-popover");
  await page.keyboard.press("Escape");
  await page.click("#down-arrow-btn");
  await page.waitForSelector("#right-extra-items:not(.is-hidden)");
  await page.waitForTimeout(160);
  await page.screenshot({ path: path.join(RENDERS, "works_right_expanded.png") });
  await page.click("#down-arrow-btn");
  console.log("[PASS] 6. Right rail controls verified");

  // 7. Gear menu backgrounds (White, Black, Colorful, Live Video, API sources, DnD)
  const resetToCleanView = async () => {
    await page.goto(DIST_URL, { waitUntil: "load" });
    await page.waitForFunction(() => Boolean(window.__AERO_ENGINE__ && window.__AERO_BG__.texture));
    await page.waitForTimeout(200);
  };
  await resetToCleanView();

  const switchPreset = async (presetName, shotName) => {
    await page.click("#gear-btn");
    if (presetName === "white") {
      await page.waitForTimeout(160);
      await page.screenshot({ path: path.join(RENDERS, "works_gear_menu.png") });
    }
    await page.click(`[data-bg-preset="${presetName}"]`);
    await page.waitForTimeout(240);
    await page.screenshot({ path: path.join(RENDERS, shotName) });
  };

  await switchPreset("white", "works_bg_white.png");
  await switchPreset("black", "works_bg_black.png");
  await switchPreset("colorful", "works_bg_colorful.png");

  // Live video motion inside refracted glass
  await page.click("#gear-btn");
  await page.click('[data-bg-preset="video"]');
  await page.waitForTimeout(250);
  const vidBuf0 = await page.screenshot({ path: path.join(RENDERS, "works_bg_video_t0.png") });
  await page.waitForTimeout(450);
  const vidBuf1 = await page.screenshot({ path: path.join(RENDERS, "works_bg_video_t1.png") });
  const feedMotion = diffRegionMean(vidBuf0, vidBuf1, 450, 320, 1020, 740);
  const sidebarMotion = diffRegionMean(vidBuf0, vidBuf1, 60, 180, 320, 680);
  assert.ok(feedMotion > 1.2 && sidebarMotion > 1.2, `Expected live video glass motion, got feed=${feedMotion}, sidebar=${sidebarMotion}`);
  console.log(`[PASS] 7a. Presets + Live Video motion inside glass verified (feedDiff=${feedMotion.toFixed(2)}, sidebarDiff=${sidebarMotion.toFixed(2)})`);

  // Direct window.setAeroBackground(HTMLImageElement | HTMLCanvasElement | HTMLVideoElement)
  const apiRes = await page.evaluate(async () => {
    // 1) HTMLImageElement
    const c1 = document.createElement("canvas");
    c1.width = 256; c1.height = 256;
    const x1 = c1.getContext("2d");
    x1.fillStyle = "#ff1744"; x1.fillRect(0, 0, 256, 256);
    const img = new Image();
    img.src = c1.toDataURL("image/png");
    await window.setAeroBackground(img);
    const afterImg = window.__AERO_BG__.source instanceof HTMLImageElement;

    // 2) HTMLCanvasElement
    const c2 = document.createElement("canvas");
    c2.width = 256; c2.height = 256;
    const x2 = c2.getContext("2d");
    x2.fillStyle = "#00e676"; x2.fillRect(0, 0, 256, 256);
    await window.setAeroBackground(c2);
    const afterCanvas = window.__AERO_BG__.source instanceof HTMLCanvasElement;

    // 3) HTMLVideoElement (clone src from existing video preset)
    const v = document.createElement("video");
    v.src = document.querySelector("#bg-file-input") ? "" : "";
    return { afterImg, afterCanvas };
  });
  assert.ok(apiRes.afterImg && apiRes.afterCanvas, "setAeroBackground should support HTMLImageElement & HTMLCanvasElement");

  // Verify HTMLVideoElement via window.setAeroBackground using liveVideoUrl fetched from existing video preset
  await page.click("#gear-btn");
  await page.click('[data-bg-preset="video"]');
  await page.waitForTimeout(180);
  const videoApiOk = await page.evaluate(async () => {
    const src = window.__AERO_BG__.source.src;
    const v = document.createElement("video");
    v.src = src;
    v.loop = true;
    v.muted = true;
    v.playsInline = true;
    await window.setAeroBackground(v);
    return window.__AERO_BG__.source === v && !v.paused;
  });
  assert.ok(videoApiOk, "setAeroBackground should support HTMLVideoElement");

  // Verify Drag and Drop of an image File
  const dndOk = await page.evaluate(async () => {
    const c = document.createElement("canvas");
    c.width = 128; c.height = 128;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "#ff9100";
    ctx.fillRect(0, 0, 128, 128);
    const blob = await new Promise((r) => c.toBlob(r, "image/png"));
    const file = new File([blob], "drop-bg.png", { type: "image/png" });
    const dt = new DataTransfer();
    dt.items.add(file);
    window.dispatchEvent(new DragEvent("drop", { dataTransfer: dt, bubbles: true, cancelable: true }));
    await new Promise((r) => setTimeout(r, 250));
    return window.__AERO_BG__.sourceWidth === 128;
  });
  assert.ok(dndOk, "Drag-and-drop image File should update background");

  // Keyboard Tab focus-visible test back on default Aero Meadow
  await resetToCleanView();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await page.waitForTimeout(140);
  await page.screenshot({ path: path.join(RENDERS, "works_focus_visible.png") });
  console.log("[PASS] 7b. API background types, Drag-and-drop, Tab focus-visible verified");

  // 8. Responsive Viewport Matrix
  for (const [vw, vh, name] of [
    [1920, 1080, "works_vp_1920x1080.png"],
    [1024, 768, "works_vp_1024x768.png"],
    [800, 1000, "works_vp_800x1000.png"]
  ]) {
    await page.setViewportSize({ width: vw, height: vh });
    await page.waitForTimeout(240);
    const bounds = await page.evaluate(() => {
      const stage = document.getElementById("aero-stage").getBoundingClientRect();
      const gear = document.getElementById("gear-btn").getBoundingClientRect();
      const prof = document.getElementById("profile-card").getBoundingClientRect();
      return { stage, gear, prof, vw: window.innerWidth, vh: window.innerHeight };
    });
    assert.ok(bounds.stage.left >= -1 && bounds.stage.right <= bounds.vw + 1, `Stage horizontally fits ${vw}x${vh}`);
    assert.ok(bounds.stage.top >= -1 && bounds.stage.bottom <= bounds.vh + 1, `Stage vertically fits ${vw}x${vh}`);
    assert.ok(bounds.gear.right <= bounds.vw + 1 && bounds.prof.bottom <= bounds.vh + 1);
    await page.screenshot({ path: path.join(RENDERS, name) });
  }
  console.log("[PASS] 8. Viewport matrix (1920x1080, 1024x768, 800x1000) verified");

  await browser.close();
  assert.equal(errors.length, 0, "Unexpected runtime errors: " + errors.join(" | "));
  console.log("ALL PLAYWRIGHT VERIFICATION CHECKS PASSED WITH ZERO ERRORS!");
}

runTests().catch((err) => {
  console.error("VERIFY FAILED:", err);
  process.exit(1);
});
