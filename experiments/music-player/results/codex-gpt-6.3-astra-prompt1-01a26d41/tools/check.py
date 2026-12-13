import sys,os,time,json,traceback
from io import BytesIO
from browser import chrome,root,renderer
from PIL import Image,ImageChops
from playwright.sync_api import expect
from build import bundle
out=root/'artifacts'/sys.argv[1];out.mkdir(exist_ok=True)
issues=[]
def pageFor(b,w=1920,h=1080,d=2):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,offline=True)
 p=c.new_page()
 def issue(msg):
  print('ISSUE',str(msg)[:1000],flush=True)
  issues.append(str(msg)[:1000])
 p.on('pageerror',issue)
 p.on('console',lambda m: issue(m.text) if m.type in ['warning','error'] and 'GPU stall due to ReadPixels' not in m.text else None)
 p.on('request',lambda req: issue('network: '+req.url) if req.url.startswith(('http:','https:')) else None)
 p.set_default_timeout(4000)
 p.goto((root/'index.html').as_uri(),wait_until='load',timeout=20000)
 p.wait_for_selector('html[data-ready=true]',state='attached',timeout=12000)
 p.evaluate('document.fonts.ready');p.wait_for_timeout(150)
 return p
def capture(p,name):
 p.wait_for_timeout(80)
 return p.screenshot(path=str(out/(name+'.png')),type='png',timeout=15000)
def baseline(p):
 a=capture(p,'untouched')
 p.wait_for_timeout(600)
 b=p.screenshot(timeout=15000)
 assert Image.open(BytesIO(a)).size==(3840,2160)
 import hashlib
 (out/'stability.txt').write_text('First PNG  '+hashlib.sha256(a).hexdigest()+'\nLater PNG  '+hashlib.sha256(b).hexdigest()+'\n')
 if a!=b:
  err=ImageChops.difference(Image.open(BytesIO(a)),Image.open(BytesIO(b))).getbbox()
  if err: (out/'later.png').write_bytes(b)
  assert err is None,err
 print('Untouched stable. Geometry:',p.evaluate("""()=>[...document.querySelectorAll('#title,#tracks,#lyrics,.cue[aria-current],.track[aria-current]')].map(e=>[e.className||e.id,e.scrollTop,e.getBoundingClientRect().y*2])"""),flush=True)
def smoke(p):
 for id,name in [('play','Pause'),('play','Play')]:
  p.locator('#'+id).click()
  expect(p.locator('#play')).to_have_attribute('aria-label',name)
 assert p.locator('#seek').get_attribute('aria-valuenow')>'54.00'
 p.locator('#mic').click();expect(p.locator('#lyrics')).to_be_hidden()
 p.locator('#mic').click();expect(p.locator('#lyrics')).to_be_visible()
 p.keyboard.press('b');expect(p.locator('dialog')).to_be_visible()
 p.keyboard.press('Escape')
 expect(p.locator('dialog')).to_be_hidden()
 print('Playback/lyrics/menu smoke passed.',flush=True)
if __name__=='__main__':
 bundle()
 with chrome() as b:
  p=pageFor(b)
  (out/'renderer.txt').write_text(p.evaluate(renderer))
  baseline(p);smoke(p)
  if 'full' in sys.argv:
   from exercise import run
   run(b,p,out,pageFor,capture)
  (out/'browser-issues.json').write_text(json.dumps(issues))
  assert not issues,issues
 print('PASS',flush=True)
