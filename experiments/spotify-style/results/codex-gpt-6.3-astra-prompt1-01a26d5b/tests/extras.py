from common import *
import sys,json,cv2 as cv,numpy as np
out=Path(sys.argv[1])
path=(ROOT/'dist/index.html').as_uri()
with sync_playwright() as p:
 browser=launch(p)
 pg=browser.new_page(viewport={'width':1184,'height':875},device_scale_factor=2,offline=True)
 errors=[]
 pg.on("pageerror",lambda exc:errors.append(str(exc)))
 pg.goto(path)
 pg.wait_for_selector("body.ready")
 def frames():
  pg.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(done))))')
 frames()
 initial=cv.imdecode(np.frombuffer(pg.screenshot(),np.uint8),cv.IMREAD_COLOR)
 # A lost WebGL context can be restored on the same canvas.
 pg.evaluate("""() => {
 let canvas=document.querySelector("#glass")
 window.ext=canvas.getContext("webgl2").getExtension("WEBGL_lose_context")
 canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();window.lost=true},{once:true})
 canvas.addEventListener("webglcontextrestored",()=>window.cameBack=true,{once:true})
 ext.loseContext()
 }""")
 pg.wait_for_function("window.lost")
 pg.wait_for_timeout(115)
 pg.evaluate("ext.restoreContext()")
 pg.wait_for_function("window.cameBack")
 frames()
 restored=cv.imdecode(np.frombuffer(pg.screenshot(path=out/"gl-restored.png"),np.uint8),cv.IMREAD_COLOR)
 loss=float(cv.absdiff(initial,restored).mean())
 print("Restored WebGL error",loss,flush=True);assert loss<1.0
 # Change physical resolution while keeping the same CSS dimensions.
 session=pg.context.new_cdp_session(pg)
 for dpr in [1.25,1,2]:
  session.send('Emulation.setDeviceMetricsOverride',{'width':1184,'height':875,'deviceScaleFactor':dpr,'mobile':False})
  pg.wait_for_timeout(140)
  print("DPR target",dpr,"actual",pg.evaluate("()=>[devicePixelRatio,innerWidth,document.getElementById('glass').width]"),flush=True)
  pg.wait_for_function(f"document.getElementById('glass').width===Math.round(1184*{dpr})",timeout=3000)
  frames()
  assert pg.locator("#stage").bounding_box()['width']==1184
 # A complete keyboard traversal must never dislodge the stage from the glass.
 for i in range(120):
  pg.keyboard.press("Tab")
  if i%10==0:
   shift=pg.evaluate("()=>[scrollX,scrollY,document.body.scrollTop,document.body.scrollLeft]")
   assert not any(shift),shift
 # Visiting a song in a paged library should preserve the loaded pages and scroll position.
 pg.locator('.list[data-list="0"]').click()
 pg.locator('#loadMore').click()
 pg.locator('.resultRow[data-index="62"] .rowArtist').click()
 pg.locator('.heroArt').click()
 pg.locator('#popup.lightbox').wait_for()
 pg.keyboard.press("Escape")
 pg.locator('#back').click()
 assert pg.locator(".resultRow").count()==80
 assert pg.locator("#other").evaluate("el=>el.scrollTop>2000")
 pg.screenshot(path=out/'long-list-restored.png')
 # A background installed at DOMContentLoaded takes priority over the slow default decode.
 pg.add_init_script("""document.addEventListener('DOMContentLoaded',()=>{
    const c=document.createElement('canvas');c.width=16;c.height=16;
    const ctx=c.getContext('2d');ctx.fillStyle='rgb(192,14,140)';ctx.fillRect(0,0,16,16);
    window.early=window.setAeroBackground(c);
 })""")
 pg.reload()
 pg.wait_for_selector("body.ready")
 assert pg.evaluate("window.early")
 frames()
 early=cv.imdecode(np.frombuffer(pg.screenshot(path=out/"early-canvas.png"),np.uint8),cv.IMREAD_COLOR)
 assert np.abs(early[70:91,352:386,:].mean((0,1))-[140,14,192]).max()<5
 assert not errors,errors
 print('DPR changes and focus traversal passed',flush=True)
 browser.close()
 # Check local-file support with the standard Playwright Chromium browser, no custom GPU flags.
 browser=p.chromium.launch(headless=True)
 ctx=browser.new_context(viewport={'width':1184,'height':875},device_scale_factor=2,offline=True)
 page=ctx.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(path)
 page.wait_for_selector("body.ready",timeout=20000)
 page.wait_for_timeout(500)
 stock=page.evaluate('''() => {const g=document.querySelector('canvas').getContext("webgl2");return [g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),g.getError()]}''')
 print("Stock Chromium",stock)
 second=cv.imdecode(np.frombuffer(page.screenshot(path=out/'stock-chromium.png'),np.uint8),cv.IMREAD_COLOR)
 change=float(cv.absdiff(initial,second).mean())
 print("Cross-browser difference",change)
 assert len(errors)==0 and not stock[-1] and change<7
 (out/'extras.json').write_text(json.dumps(dict(context_restoration_error=loss,stock_chromium=stock,cross_browser_error=change,tab_traversal=120,DPR=[1.25,1,2],earlyCanvas=True,secondaryArtwork=True,longListHistory=True,issues=errors),indent=2))
 browser.close()
