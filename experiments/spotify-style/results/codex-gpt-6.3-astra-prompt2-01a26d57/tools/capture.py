"""Capture the local demo in one pinned Chromium build. Run via capture.sh."""
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = Path.home() / ".cache/ms-playwright/chromium-1228/chrome-linux64/chrome"
OUT = ROOT / "comparisons"
BAR = (0, 1520, 2368, 1750)
VIEWS = {
    "full": "",
    "checkerboard": "?wallpaper=checkerboard",
    "css": "?glass=css",
    "css-checkerboard": "?glass=css&wallpaper=checkerboard",
}
FLAGS = [
    "--force-color-profile=srgb",
    "--enable-gpu", "--ignore-gpu-blocklist", "--enable-webgl",
    "--use-gl=angle", "--use-angle=vulkan", "--enable-features=Vulkan",
    "--disable-vulkan-surface",
]


def capture(browser, name, query):
    page = browser.new_page(viewport={"width": 1184, "height": 875}, device_scale_factor=2)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: print(f"{name} {msg.type} {msg.text}")
            if msg.type in ("warning", "error") else None)
    page.mouse.move(0, 0)
    page.goto((ROOT / "index.html").as_uri() + query)
    if errors:
        raise RuntimeError(errors)
    page.wait_for_function("window.demoReady === true")
    page.evaluate("""async () => {
        await document.fonts.ready;
        await Promise.all(Array.from(document.images, img => img.decode()));
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    classes = page.locator("#stage").get_attribute("class").split()
    if ("glass=css" in query) != ("css-glass" in classes):
        raise RuntimeError(f"{name} started in the wrong rendering mode")
    if ("checkerboard" in query) != ("grid" in classes):
        raise RuntimeError(f"{name} loaded the wrong wallpaper")
    if name == "full":
        renderer = page.evaluate("""() => {
            const gl = document.createElement('canvas').getContext('webgl2');
            if (!gl) return 'WebGL2 unavailable';
            const ext = gl.getExtension('WEBGL_debug_renderer_info');
            const result = gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
            gl.getExtension('WEBGL_lose_context')?.loseContext();
            return result;
        }""")
        print(f"Chromium {browser.version} · WebGL2 {renderer}")
    path = OUT / f"{name}.png"
    page.screenshot(path=path, animations="disabled", caret="hide", scale="device")
    if errors:
        raise RuntimeError(errors)
    page.close()
    with Image.open(path) as shot:
        if shot.size != (2368, 1750):
            raise ValueError(f"{name} image has unexpected dimensions {shot.size}")
        if name != "full":
            shot.crop(BAR).save(OUT / f"{name}-bar.png", compress_level=1)
    print(f"Saved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    # Select the box's NVIDIA Vulkan driver only for this child process.
    icd = "/usr/share/vulkan/icd.d/nvidia_icd.json"
    if Path(icd).exists():
        os.environ["VK_ICD_FILENAMES"] = icd
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(executable_path=CHROME, headless=True, args=FLAGS,
                                    ignore_default_args=["--enable-unsafe-swiftshader"])
        try:
            for mode, params in VIEWS.items():
                capture(chrome, mode, params)
                if "all" not in sys.argv[1:]:
                    break
        finally:
            chrome.close()
