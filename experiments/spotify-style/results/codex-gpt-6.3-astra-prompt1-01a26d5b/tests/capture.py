from common import *
import json,sys
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=launch(p)
 page=b.new_page(viewport=dict(width=1184,height=875),device_scale_factor=2,offline=True)
 errors=[]
 def log(s): print(s,flush=True);errors.append(s)
 page.on('pageerror',lambda e:log(str(e)+str(e.stack)[:500]))
 page.on('console',lambda e:log(e.text[:1200]) if e.type in ('warning','error') else None)
 page.goto((ROOT/'dist/index.html').as_uri())
 try:page.wait_for_selector('body.ready',timeout=5500)
 except: print('LOAD FAILED')
 page.wait_for_timeout(350)
 print(page.evaluate('''() => {let gl=document.querySelector("canvas").getContext("webgl2");return gl&&[gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL),gl.getError(),gl.drawingBufferWidth,gl.drawingBufferHeight]}'''))
 page.screenshot(path=out/'full.png')
 (out/'errors.json').write_text(json.dumps(errors,indent=2))
 b.close()
