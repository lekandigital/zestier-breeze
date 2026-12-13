"""Verify the unpacked demo with all network requests disabled in Chromium."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from capture import CHROME, FLAGS, ROOT, OUT

icd = Path("/usr/share/vulkan/icd.d/nvidia_icd.json")
if icd.exists():
    os.environ["VK_ICD_FILENAMES"] = str(icd)

with TemporaryDirectory(dir=ROOT / "tmp") as tmp, sync_playwright() as pw:
    folder = Path(tmp)
    with ZipFile(ROOT / "spotify-aero.zip") as archive:
        assert not any(s.startswith(("targets/", "comparisons/")) for s in archive.namelist())
        archive.extractall(folder)
    browser = pw.chromium.launch(executable_path=CHROME, headless=True, args=FLAGS,
                                 ignore_default_args=["--enable-unsafe-swiftshader"])
    try:
        page = browser.new_page(viewport={"width": 1184, "height": 875}, device_scale_factor=2,
                                offline=True)
        requests, errors = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: requests.append(request.url.split(",")[0]))
        page.goto((folder / "index.html").as_uri())
        page.wait_for_function("window.demoReady === true")
        assert page.locator("#optics").is_visible()
        page.screenshot(path=folder / "portable.png")
        with Image.open(folder / "portable.png") as test, Image.open(OUT / "full.png") as expected:
            assert np.array_equal(np.asarray(test), np.asarray(expected)), "ZIP frame differs"
        page.locator("#search").fill("ride")
        page.screenshot(path=OUT / "search.png", caret="hide")
        page.locator("#search").press("Enter")
        page.locator("#next").click()
        assert page.locator("#now-title").inner_text() == "Dem Haters"
        assert not errors, errors
        assert all(url.startswith(("data:", folder.as_uri() + "/")) for url in requests)
        print(f"Offline ZIP passed and frame is identical. All {len(requests)} resources are local.")
    finally:
        browser.close()
