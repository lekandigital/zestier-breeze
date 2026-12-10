#!/usr/bin/env node
// Capture the scoreboard in the box's Chrome (headless), light and dark, named and blind.
//
//   node board-capture.mjs --board ~/aero-glass-repro/board --out <dir> [--run 0] [--mode side]
//
// Writes board-light.png, board-dark.png and board-blind-dark.png (full page, 1440 px wide).
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, a, i, all) => (a.startsWith('--') ? [...acc, [a.slice(2), all[i + 1] && !all[i + 1].startsWith('--') ? all[i + 1] : '1']] : acc), []),
);
const BOARD = path.resolve(args.board);
const OUT = path.resolve(args.out);
const RUN = args.run || '0';
const MODE = args.mode || 'side';
fs.mkdirSync(OUT, { recursive: true });
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'aero-board-chrome-'));
const context = await chromium.launchPersistentContext(profile, {
  executablePath: args.chrome || '/usr/bin/google-chrome-stable', headless: true,
  args: ['--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files'],
  viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1,
});
try {
  const page = context.pages()[0] || (await context.newPage());
  for (const [file, theme, name] of [['scoreboard.html', 'light', 'board-light.png'], ['scoreboard.html', 'dark', 'board-dark.png'], ['scoreboard-blind.html', 'dark', 'board-blind-dark.png']]) {
    await page.goto(`file://${path.join(BOARD, file)}?theme=${theme}&run=${RUN}&mode=${MODE}`, { waitUntil: 'load' });
    await page.waitForFunction(() => [...document.images].every((i) => i.complete), null, { timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(OUT, name), fullPage: true });
    console.log('captured', name);
  }
} finally {
  await context.close();
  fs.rmSync(profile, { recursive: true, force: true });
}
