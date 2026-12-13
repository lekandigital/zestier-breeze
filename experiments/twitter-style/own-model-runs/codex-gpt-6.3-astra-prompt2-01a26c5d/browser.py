from playwright.sync_api import sync_playwright
from pathlib import Path
from contextlib import contextmanager

chromium=Path('~/.cache/ms-playwright/chromium-1228/chrome-linux64/chrome').expanduser()
@contextmanager
def open_browser():
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=str(chromium),headless=True,args=[
          '--enable-gpu', '--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan',
          '--disable-vulkan-surface', '--disable-dev-shm-usage','--ignore-gpu-blocklist',
          '--force-color-profile=srgb','--hide-scrollbars'])
        try: yield b
        finally: b.close()

if __name__=='__main__':
    with open_browser() as b:
        page=b.new_page(viewport={'width':1535,'height':1024},device_scale_factor=1)
        print(b.version,page.evaluate('''() => { const gl = document.createElement("canvas").getContext("webgl2");return gl && gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}'''))
