"""Run after acquiring the box's GPU claim, with the same environment as capture.py."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from capture import CHROME, FLAGS, ROOT, VIEWS

URL = (ROOT / "index.html").as_uri()
VIEWPORT = {"width": 1184, "height": 875}
# Native design coordinates, before the stage's uniform scale and centering.
BOXES = {
    "#stage": (0, 0, 2368, 1750),
    "#sidebar": (25, 154, 496, 1368),
    "#search": (710.5, 47.5, 784.5, 78),
    ".album-jewel img": (608, 213, 399, 406),
    "#dock": (19, 1546, 2330, 189),
    "#play": (1137, 1568, 92, 93),
    "#now-cover": (55, 1575, 130, 129),
}


def mode(page, css=False, grid=False):
    classes = page.locator("#stage").evaluate("el => [...el.classList]")
    assert ("css-glass" in classes) == css, (page.url, classes, css)
    assert ("grid" in classes) == grid, (page.url, classes, grid)
    canvas = page.locator("#optics")
    if css:
        expect(canvas).to_be_hidden()
        expect(page.locator("#dock")).not_to_have_css("background-image", "none")
    else:
        expect(canvas).to_be_visible()
        assert canvas.evaluate("""el => {
            const gl = el.getContext("webgl2");
            return gl && !gl.isContextLost();
        }"""), "Expected an active WebGL2 renderer"


def load(page, query="", **expected):
    page.goto(URL + query)
    page.wait_for_function("window.demoReady === true", timeout=20000)
    mode(page, **expected)


def layout(page, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
    zoom = min(width / 2368, height / 1750)
    left, top = (width - 2368 * zoom) / 2, (height - 1750 * zoom) / 2
    for selector, (x, y, w, h) in BOXES.items():
        actual = page.locator(selector).bounding_box()
        expected = dict(x=left + x * zoom, y=top + y * zoom, width=w * zoom, height=h * zoom)
        assert actual and all(abs(actual[k] - v) <= 2 for k, v in expected.items()), (
            selector, (width, height), actual, expected
        )
    canvas = page.locator("#optics")
    if canvas.is_visible():
        pixels = canvas.evaluate("el => [el.width, el.height]")
        expected = [round(n * zoom * 2) for n in (2368, 1750)]
        assert all(abs(a - b) <= 1 for a, b in zip(pixels, expected)), (pixels, expected)


def controls(page):
    find = page.locator
    search, results = find("#search"), find("#results")
    search.fill("final")
    expect(results).to_be_visible()
    expect(results).to_contain_text("Final Goodbye")
    search.press("Enter")
    expect(find("#now-title")).to_have_text("Final Goodbye")
    expect(find("#duration")).to_have_text("3:16")
    search.fill("ride")
    expect(results).to_be_visible()
    search.press("Escape")
    expect(results).to_be_hidden()
    expect(find("#now-title")).to_have_text("Final Goodbye")

    find("#play").click()
    expect(find("#play.paused")).to_be_visible()
    seek = find("#seek")
    seek.click()  # The midpoint of the range is 1:38 on this track.
    assert abs(float(seek.input_value()) - 98) < 2, seek.input_value()
    minutes, seconds = map(int, find("#elapsed").inner_text().split(":"))
    assert abs(minutes * 60 + seconds - float(seek.input_value())) < 1
    find("#play").click()
    expect(find("#play.paused")).to_have_count(0)
    page.wait_for_function(
        "t => Number(document.querySelector('#seek').value) > t",
        arg=float(seek.input_value()), timeout=4000
    )

    volume = find("#volume")
    volume.click()
    level = volume.input_value()
    assert abs(float(level) - 50) < 3, level
    for pressed, value in (("true", "0"), ("false", level)):
        find("#mute").click()
        expect(find("#mute")).to_have_attribute("aria-pressed", pressed)
        expect(volume).to_have_value(value)

    find("#next").click()
    expect(find("#now-title")).to_have_text("Break It Off")
    find("#prev").click()
    expect(find("#now-title")).to_have_text("Final Goodbye")
    for key in ("like", "shuffle", "repeat"):
        button = find("#" + key)
        for pressed in ("true", "false"):
            button.click()
            expect(button).to_have_attribute("aria-pressed", pressed)
            if key == "like":
                expect(find(".track-row.active .track-save")).to_have_attribute("aria-pressed", pressed)


def verify(browser):
    page = browser.new_page(viewport=VIEWPORT, device_scale_factor=2)
    errors = []
    page.on("console", lambda msg: print("Browser:", msg.text[:880]) if msg.type in ("warning","error") else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    page.set_default_navigation_timeout(20000)
    try:
        load(page)
        controls(page)
        page.locator("#search").fill("no song like this")
        expect(page.locator("#results")).to_contain_text("No matches")
        page.locator("#search").fill("Chill")
        page.locator("#results button").first.click()
        expect(page.locator("#panel-name")).to_have_text("Chill Vibes")
        page.keyboard.press("Escape")
        page.locator("#search").fill("Rihanna")
        page.locator("#search").press("Enter")
        expect(page.locator("#panel-name")).to_have_text("Rihanna")
        page.keyboard.press("Escape")
        expect(page.locator("#results")).to_be_hidden()
        page.locator(".track-row.active .track-play").click()
        expect(page.locator("#play.paused")).to_be_visible()
        page.locator("#seek").click()
        page.locator(".track-row.active .track-play").click()
        assert float(page.locator("#seek").input_value()) > 90
        page.locator("#profile").click()
        page.locator("#options button").nth(1).click()
        mode(page, grid=True)
        page.keyboard.press("g")
        mode(page)
        page.evaluate("""() => {
          window.loss=document.querySelector('#optics').getContext('webgl2').getExtension('WEBGL_lose_context');
          loss.loseContext();
        }""")
        page.wait_for_selector("#stage.css-glass")
        mode(page,css=True)
        page.evaluate("loss.restoreContext()")
        page.wait_for_selector("#stage:not(.css-glass)")
        mode(page)
        print("Passed empty search, playlist, artist, profile and WebGL context recovery.")
        print("Passed search, playback, seek, volume, save, shuffle and repeat.")
        for size in ((820, 620), (1580, 900), (1184, 875)):
            layout(page, *size)
        for key, css, grid in (("g", False, True), ("c", True, True),
                               ("g", True, False), ("c", False, False)):
            page.keyboard.press(key)
            mode(page, css, grid)
        for query in VIEWS.values():
            if query:
                load(page, query, css="glass=css" in query, grid="wallpaper=checkerboard" in query)
        layout(page, 820, 620)
        print("Passed resize, keyboard and query mode switches.")

        # Simulate unavailable WebGL on a fresh load, without changing Chromium flags.
        page.add_init_script("""
            const original = HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext = function (name, ...args) {
                if (name.includes('webgl')) return null;
                return original.call(this, name, ...args);
            };
        """)
        load(page, css=True)
        layout(page, 1580, 900)
        expect(page.locator("#play")).to_be_enabled()
        assert not errors, errors
        print("Passed automatic CSS fallback with WebGL unavailable.")
    finally:
        page.close()


if __name__ == "__main__":
    icd = Path("/usr/share/vulkan/icd.d/nvidia_icd.json")
    if icd.exists():
        os.environ["VK_ICD_FILENAMES"] = str(icd)
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(executable_path=CHROME, headless=True, args=FLAGS,
                                    ignore_default_args=["--enable-unsafe-swiftshader"])
        try:
            verify(chrome)
        finally:
            chrome.close()
