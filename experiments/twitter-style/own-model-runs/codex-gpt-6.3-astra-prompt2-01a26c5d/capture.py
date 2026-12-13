import sys
from browser import *
from PIL import Image,ImageChops
import numpy as np
from skimage.metrics import structural_similarity as ssim
from urllib.parse import urlencode

here=Path(__file__).resolve().parent
out=here/'checks'
ref=Image.open('targets/reference.png').convert('RGB')
pill=Image.open('targets/e7-glass-pill-search-bar.png').convert('RGB')
def zoom(im):
    return im.resize((1024,162),Image.Resampling.BILINEAR,box=(1034.44,34.41,1407.07,93.48))
def pair(a,b,tag,vertical=True):
    w,h=a.size
    new=Image.new('RGB',(w if vertical else 2*w+4, 2*h+4 if vertical else h),'#222532')
    new.paste(a,(0,0))
    new.paste(b,(0,h+4) if vertical else (w+4,0))
    new.save(out/(tag+'-pair.png'))
    diff=ImageChops.difference(a,b)
    diff.point(lambda v:min(255,v*4)).save(out/(tag+'-diff.png'))
    e=np.asarray(a).astype(float)-np.asarray(b)
    print(tag,'RGB RMSE %.3f'%np.mean(e**2)**.5,'MAE %.3f'%np.abs(e).mean(),'SSIM %.4f'%ssim(np.asarray(a),np.asarray(b),channel_axis=2),flush=True)
def test(b,mode):
    page=b.new_page(viewport={'width':1535,'height':1024},device_scale_factor=1)
    page.on('console',lambda msg: print(msg.type,msg.text[:2400] if msg.type=='error' else msg.text[:1000],flush=True))
    page.on('pageerror',lambda err: print('error',err))
    args={}
    if 'css' in mode:args['renderer']='css'
    if 'grid' in mode:args['wallpaper']='checkerboard'
    if 'solo' in mode:args['view']='pill'
    page.goto((here/'index.html').as_uri()+'?'+urlencode(args))
    page.wait_for_selector('body[data-ready]',timeout=8000)
    page.evaluate("() => new Promise(r=> requestAnimationFrame(()=>requestAnimationFrame(r)))")
    result=page.evaluate('document.body.dataset.mode')
    print(mode,result,flush=True)
    if result=='webgl':
        print(page.evaluate('''() => { const gl = document.querySelector("canvas").getContext("webgl2");return gl && gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}'''))
    assert result==('css' if 'css' in mode else 'webgl'),(mode,result)
    file=out/(mode+'.png')
    page.screenshot(path=file)
    page.close()
    im=Image.open(file).convert('RGB')
    cropped=im.crop((256,431,1280,593)) if 'solo' in mode else zoom(im)
    cropped.save(out/(mode+'-pill.png'))
    if 'grid' not in mode:
        pair(pill,cropped,mode+'-pill')
        if 'solo' not in mode:
            pair(ref,im,mode,False)
if __name__=='__main__':
    with open_browser() as b:
        print('Chromium',b.version)
        for mode in sys.argv[1:]:test(b,mode)

