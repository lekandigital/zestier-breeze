from pathlib import Path
import os,sys
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
config=['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-webgpu','--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface','--disable-gpu-sandbox','--force-color-profile=srgb','--disable-background-networking','--disable-dev-shm-usage','--disable-software-rasterizer']
renderer="""()=>{let c=document.createElement('canvas'),g=c.getContext('webgl2');return g ? g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL):'no webgl2'}"""
@contextmanager
def chrome():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path='/usr/bin/google-chrome-stable',headless=True,args=config)
  try:
   t=b.new_page()
   name=t.evaluate(renderer)
   print('Renderer:',name,flush=True)
   assert 'NVIDIA' in name and 'SwiftShader' not in name,name
   t.close()
   yield b
  finally:b.close()
if __name__=='__main__':
 with chrome():pass
