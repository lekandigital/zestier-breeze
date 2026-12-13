from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
def launch(p):
 return p.chromium.launch(executable_path='/usr/bin/google-chrome-stable',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-gpu','--use-angle=vulkan','--disable-features=Vulkan','--disable-vulkan-surface','--disable-gpu-rasterization','--disable-accelerated-2d-canvas','--ignore-gpu-blocklist','--force-color-profile=srgb','--disable-background-networking','--disable-default-apps','--disable-component-update','--font-render-hinting=none','--disable-sync','--no-first-run','--no-default-browser-check'])
if __name__=='__main__':
 with sync_playwright() as p:
  b=launch(p)
  page=b.new_page()
  print(page.evaluate('''() => {let gl=document.createElement("canvas").getContext("webgl2");return gl&&gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}'''))
  b.close()
