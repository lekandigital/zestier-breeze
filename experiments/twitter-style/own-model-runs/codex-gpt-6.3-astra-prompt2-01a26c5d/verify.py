"""Exercise the local file and user interactions without an HTTP server."""
from browser import *
from PIL import Image
from io import BytesIO
import numpy as np
import base64, hashlib, re

root = Path(__file__).resolve().parent
def check_assets():
    html=(root/'index.html').read_text()
    def digest(data): return hashlib.sha256(data).hexdigest()
    found=[digest(base64.b64decode(s)) for s in re.findall(r'data:image/(?:png|jpeg);base64,([a-zA-Z0-9+/=]+)',html)]
    expected=[digest(f.read_bytes()) for f in (root/'assets').glob('*.png')]
    assert len(found)==2 and sorted(found)==sorted(expected)
    assert 'reference.png' not in html and 'e7-glass-pill-search-bar' not in html
    print('All embedded bitmaps match the supplied wallpaper and checkerboard.',flush=True)
def verify(b):
    check_assets()
    page=b.new_page(viewport={'width':1535,'height':1024},device_scale_factor=1)
    errors, network=[],[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
    page.set_default_timeout(14000)
    def wait(mode):
        page.wait_for_function("mode=>document.body.dataset.ready==='true'&&document.body.dataset.mode===mode",arg=mode)
        page.evaluate('() => new Promise(resolve => requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
    page.goto((root/'index.html').as_uri())
    wait('webgl')
    assert page.locator('canvas').count()==1
    gpu=page.evaluate('''() => {const gl=document.querySelector("canvas").getContext("webgl2"); return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}''')
    assert '3090' in gpu
    print(gpu,flush=True)
    query,settings=page.locator('#query'), page.locator('#settings')
    def focus():
        assert query.evaluate('q=>document.activeElement===q')
    page.keyboard.press('/')
    focus()
    page.keyboard.type('aero bc/p')
    page.keyboard.press('Enter')
    assert query.input_value()=='aero bc/p'
    assert page.locator('#status').text_content()=='Search submitted for aero bc/p'
    page.keyboard.press('Escape')
    assert query.input_value()==''
    page.keyboard.press('Escape')
    page.locator('[data-action=search]').click()
    focus()
    page.keyboard.press('Escape')
    print('Keyboard search, typing, local submit, clearing and sidebar search passed.',flush=True)
    settings.click()
    page.locator('#grid').check()
    wait('webgl')
    page.keyboard.press('Escape')
    assert not page.locator('#options').is_visible()
    def pixels():
        return np.array(Image.open(BytesIO(page.screenshot())).convert('RGB'))
    grid=pixels()
    # Measure line displacements by thresholding the central and rim rows.
    def crossings(y):
        return np.flatnonzero(np.diff((grid[y,1100:1360,0]>160).astype(int)))+1101
    middle=crossings(62)
    assert np.all(middle%16==0),middle
    bevel=crossings(44)
    offset=np.abs((bevel+8)%16-8)
    assert (offset>=1).sum()>=5 and offset.max()>=2, (bevel,offset)
    print('Grid positions in center and at bevel',middle.tolist(),bevel.tolist(),flush=True)
    page.keyboard.press('c')
    wait('css')
    assert page.locator('#fallback').is_visible()
    assert not page.locator('canvas').is_visible()
    assert 'checkerboard' in page.url and 'renderer=css' in page.url
    page.keyboard.press('b')
    wait('css')
    assert pixels()[1000,12,1]>pixels()[1000,12,2]
    page.keyboard.press('p')
    wait('css')
    assert not page.locator('#controls').is_visible()
    assert settings.is_visible() and page.locator('#searchform').bounding_box()['width'] > 950
    query.click()
    page.keyboard.type("Lens")
    page.keyboard.press('Enter')
    assert query.input_value()=="Lens"
    page.keyboard.press('Escape')
    page.keyboard.press('Escape')
    page.keyboard.press('c')
    wait('webgl')
    assert 'view=pill' in page.url
    settings.click()
    page.locator('#solo').uncheck()
    wait('webgl')
    page.keyboard.press('Escape')
    assert page.locator('#controls').is_visible()
    print('Wallpaper, CSS and pill switches passed.',flush=True)
    for width,height in [(1280,720),(819,820),(390,844),(1920,1080),(1535,1024)]:
        page.set_viewport_size({'width':width,'height':height})
        page.wait_for_function('s=>Math.abs(document.getElementById("lens").width-s)<2',arg=min(width,1535*height/1024))
        wait('webgl')
        stage=page.locator('#artboard').bounding_box()
        scale=min(width/1535,height/1024)
        assert abs((stage['x']+stage['width']/2)-width/2)<=.55
        assert abs((stage['y']+stage['height']/2)-height/2)<=.55
        assert abs(page.locator('#searchform').bounding_box()['width']/scale-349)<.25
        query.click()
        focus()
        page.keyboard.press('Escape')
        if width in [390,1280]:
            page.screenshot(path=root/'checks'/f'resize-{width}.png')
    print('Scaling, alignment and hit testing passed.',flush=True)
    page.keyboard.press('/')
    page.keyboard.type('Aero glass')
    page.keyboard.press('Enter')
    page.wait_for_timeout(520)
    page.screenshot(path=root/'checks'/'search-typed.png')
    page.keyboard.press('Escape')
    page.keyboard.press('Escape')
    page.evaluate('''()=>{let gl=document.querySelector('canvas').getContext('webgl2');window.ext=gl.getExtension('WEBGL_lose_context');ext.loseContext()}''')
    wait('css')
    page.keyboard.press('/')
    focus()
    page.keyboard.type('Offline')
    page.wait_for_timeout(600)
    page.evaluate('ext.restoreContext()')
    wait('webgl')
    assert query.input_value()=='Offline'
    page.close()
    page=b.new_page(viewport={'width':1535,'height':1024},device_scale_factor=1)
    page.add_init_script("""const nativeContext=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...other) {
      return type.startsWith("webgl")?null:nativeContext.call(this,type,...other)
    };""")
    page.goto((root/'index.html').as_uri())
    wait('css')
    assert page.locator('#fallback .search').is_visible()
    assert not errors and not network,(errors,network)
    print('Context loss, recovery and no WebGL passed. No external requests or page errors.',flush=True)
    page.close()
if __name__=='__main__':
    with open_browser() as browser: verify(browser)
