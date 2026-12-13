from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlparse
from probe import args
import json,sys,contextlib,functools,hashlib
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*arg): pass
 def translate_path(self,path):
  p=Path(super().translate_path(path)).resolve()
  return str(p) if Path(self.directory) in p.parents else str(Path(self.directory)/'index.html')
@contextlib.contextmanager
def session(directory=root/'public',width=1535,height=1024,dpr=1):
 with ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=directory)) as server:
  th=Thread(target=server.serve_forever,daemon=True);th.start()
  origin='http://127.0.0.1:'+str(server.server_port)
  try:
   with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=p.chromium.executable_path,args=args)
    try:
     page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=dpr, color_scheme="light",service_workers='block')
     history=[];errors=[]
     def route(r):
      history.append(r.request.url)
      if not r.request.url.startswith((origin+'/','blob:'+origin+'/')) or 'reference' in r.request.url: errors.append('blocked '+r.request.url);r.abort()
      else:r.continue_()
     page.route('**/*',route)
     page.on('console',lambda m: (errors.append(m.text),print(m.text,flush=True)) if m.type=='error' else None)
     page.on('pageerror',lambda e:(errors.append(str(e)),print(str(e),flush=True)))
     yield page,origin,history,errors
    finally: browser.close()
  finally: server.shutdown()
def snap(session,out,reload=False,query=''):
 page,origin,history,errors=session
 out.mkdir(exist_ok=True,parents=True);history.clear();errors.clear()
 if reload: page.reload(wait_until='load')
 else: page.goto(origin+'/index.html'+query,wait_until='load')
 page.wait_for_function('window.ready || window.failure',timeout=35000)
 status=page.evaluate('window.failure || window.ready')
 print(status,flush=True)
 if type(status)==dict and status["glError"]==37442 and not reload:
  page.reload(); page.wait_for_function("window.ready || window.failure",timeout=30000); status=page.evaluate("window.failure || window.ready"); print("Recreated lost context",status)
 assert type(status)==dict and status["glError"]==0 and (status["width"],status["height"])==(1535,1024),status
 assert type(status)==dict and '3090 Ti' in status['gpu'] and status['dpr']==1, status
 assert not errors,errors
 viewport=page.evaluate('[window.innerWidth,window.innerHeight,window.visualViewport.scale,window.devicePixelRatio]')
 assert viewport==[1535,1024,1,1],viewport
 page.screenshot(path=out/'browser.png',animations='disabled',type='png')
 (out/'capture.json').write_text(json.dumps(dict(status=status,viewport=viewport,requests=history,errors=errors),indent=2))
if __name__=='__main__':
 out=root/'artifacts'/sys.argv[1]
 with session() as sess:
  snap(sess,out,query=next((arg for arg in sys.argv[2:] if arg.startswith('?')),''))
  if '--reload' in sys.argv:
   snap(sess,out/'reload',reload=True)
   from PIL import Image,ImageChops
   diff=ImageChops.difference(*[Image.open(d/'browser.png').convert('RGB') for d in [out,out/'reload']])
   print('Reload RGB maxima:',diff.getextrema());assert diff.getbbox() is None
