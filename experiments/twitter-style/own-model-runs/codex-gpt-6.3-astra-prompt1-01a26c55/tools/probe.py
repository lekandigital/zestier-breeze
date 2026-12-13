from playwright.sync_api import sync_playwright
args = ['--force-color-profile=srgb','--enable-gpu','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=vulkan','--disable-vulkan-surface','--disable-dev-shm-usage']
info='''() => {let gl=document.createElement('canvas').getContext('webgl2'); if(!gl) return null;let dbg=gl.getExtension("WEBGL_debug_renderer_info");return {gpu:dbg&&gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL),float:!!gl.getExtension('EXT_color_buffer_float')}}'''
if __name__=='__main__':
 with sync_playwright() as p:
  b=p.chromium.launch(headless=True,executable_path=p.chromium.executable_path,args=args)
  print(b.new_page().evaluate(info))
  b.close()
