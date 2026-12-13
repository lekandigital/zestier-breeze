from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops
import numpy as np,sys,os,time
os.environ["VK_ICD_FILENAMES"]="/usr/share/vulkan/icd.d/nvidia_icd.json"
base=Path(__file__).resolve().parents[1]
os.chdir(base)
root=Path('captures')
def launch(p):
    return p.chromium.launch(channel='chromium',headless=True,args=['--enable-gpu','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--disable-dev-shm-usage','--force-color-profile=srgb','--no-first-run'])
def openPage(b,query='',viewport=(1920,1080),dpr=2):
    page=b.new_page(viewport=dict(zip(('width','height'),viewport)),device_scale_factor=dpr)
    page.on('console',lambda msg: print(msg.type,msg.text[:3000]) if msg.type in ['error','warning'] else None)
    page.on('pageerror',lambda e: print(e))
    page.goto((base/'index.html').as_uri()+'?'+query)
    page.wait_for_selector('body[data-renderer]')
    page.evaluate("document.fonts.ready")
    page.evaluate("Promise.all([...document.images].map(im=>im.decode()))")
    page.wait_for_timeout(180)
    print(b.version,page.evaluate("""()=>{let gl=document.body.dataset.renderer==='css'?null:document.querySelector('canvas').getContext('webgl2');return [document.body.dataset.renderer,gl?.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL)]}"""))
    return page
def capture(page,name):
    pg=root/(name+'.png')
    page.screenshot(path=pg, animations='disabled',timeout=30000)
    img=Image.open(pg).convert('RGB')
    if img.size!=(3840,2160):return
    crop=img.crop((1050,1730,2070,2030))
    crop.save(root/(name+'-buttons.png'))
    if 'checkerboard' in page.url:
        img.resize((1536,864)).save(root/(name+'-small.png'))
        return
    target=Image.open('references/playback-buttons.png')
    pair=Image.new('RGB',(2040,300))
    pair.paste(target);pair.paste(crop,(1020,0))
    pair.save(root/(name+'-buttons-comparison.png'))
    for area,a,r in [('buttons',crop,target),('full',img,Image.open('references/reference.png'))]:
        if area=='full' and name=='final':
            side=Image.new('RGB',(7680,2160))
            side.paste(r);side.paste(img,(3840,0))
            side.save(root/(name+'-comparison.png'),compress_level=2)
            side.resize((2560,720)).save(root/(name+'-comparison-small.png'))
        d=ImageChops.difference(a,r)
        err=np.asarray(d)
        print(area, 'MAE',round(err.mean(),3),'RMSE',round(np.sqrt(np.mean(np.square(err,dtype=float))),3),'p95',np.percentile(err,95))
        if area=='full':
            d.point(lambda c: c*4).resize((1536,864)).save(root/(name+'-diff.png'))
            img.resize((1536,864)).save(root/(name+'-small.png'))
if __name__=='__main__':
    with sync_playwright() as pl:
        browser=launch(pl)
        for arg in sys.argv[1:]:
            name,_,query=arg.partition('?')
            page=openPage(browser,query)
            assert page.locator('body').get_attribute('data-renderer') == ('css' if 'glass=css' in query else 'webgl')
            capture(page,name)
            page.close()
        browser.close()
