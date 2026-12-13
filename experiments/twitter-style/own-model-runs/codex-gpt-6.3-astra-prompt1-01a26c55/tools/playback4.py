"""A/B measurement of first-interaction and subsequent video performance."""
from pathlib import Path
import json,sys
from capture import root,session
from stream import start
from fix1 import ready,sizes
out=root/'artifacts'/sys.argv[1]/'playback'
out.mkdir(parents=True,exist_ok=True)
code=(root/'tools/stream.js').read_text()
saved=Path.home()/'aero-glass-runs-2026-12-12/before-fix4/public'
def measure(tag,kind,p):
 p.evaluate('''() => {
    window.events = []
    window.stamp = e => events.push([performance.now(),e.target.id||e.target.getAttribute("aria-label")||e.target.tagName])
    document.addEventListener('click',stamp,true)
 }''')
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
 r['events']=p.evaluate('''()=>{document.removeEventListener("click",stamp,true);return events.map(([t,id])=>[t-window.epoch,id])}''')
 (out/(tag+'-'+kind+'.json')).write_text(json.dumps(r,indent=2))
 print(tag,kind,r['n'],r['videoCallbacks'],r['dropped'],r['completeMs'],r['events'][:4],flush=True)
 assert r['n']==240 and not r['glError']
code=code.replace('const t0=performance.now()', 'const t0=window.epoch=performance.now()')
for tag,folder in [('saved',saved),('current',root/'public')]:
 with session(directory=folder,width=1800,height=1001,dpr=2) as (p,origin,history,errors):
  p.goto(origin+'/index.html')
  ready(p)
  start(p,'long.webm')
  measure(tag,'first',p)
  p.evaluate('playing.currentTime=0')
  p.wait_for_function('!playing.seeking && playing.readyState>2')
  measure(tag,'next',p)
  assert not errors, errors

