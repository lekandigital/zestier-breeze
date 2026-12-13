"""Test delivered frames during typing, opening menus, and posting."""
import json,sys
from capture import root,session
from stream import start
from fix1 import ready,sizes
out=root/'artifacts'/sys.argv[1]
for label in ['native','mac-size']:
 w,h,dpr=sizes[label]
 with session(width=w,height=h,dpr=dpr) as (p,origin,history,errors):
  path=out/label
  path.mkdir(exist_ok=True,parents=True)
  p.goto(origin+'/index.html')
  ready(p)
  start(p,'long.webm')
  code=(root/'tools/stream.js').read_text()
  p.evaluate('window.timings=('+code+')({n:240,fps:24});void 0')
  p.wait_for_timeout(1300)
  for i in range(3):
   p.locator('#composer').click()
   p.keyboard.type('A live post '+str(i),delay=42)
   p.locator('#post').click()
   p.locator('#settings').click()
   p.wait_for_timeout(510)
   p.keyboard.press('Escape')
   p.locator('article').first.get_by_label('Like',exact=True).click()
   p.locator('#audience').click()
   p.wait_for_timeout(610)
   p.keyboard.press('Escape')
  r=p.evaluate('window.timings')
  print(label,{k:v for k,v in r.items() if type(v)!=list},flush=True)
  (path/'interaction-performance.json').write_text(json.dumps(r,indent=2))
  assert not r['glError'] and not errors
  p.screenshot(path=path/'live-posts.png')

