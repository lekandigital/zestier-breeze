"""Regression for clear live search and settings lenses. Run with tools/check-lenses."""
from pathlib import Path
import json, sys
from capture import session, root
from fix1 import ready, draw, key, shot, identical, sizes, check_layout, pattern
from stream import start, speed, file, media

output=root/'artifacts/fix2'
saved=Path.home()/'aero-glass-runs-2026-12-12/before-fix2/public'
sources=['checker','white','black','red','yellow','rainbow','sky','dropped-image']
rainbow="""()=>{
  const c=document.createElement('canvas')
  c.width=1535;c.height=1024
  const ctx=c.getContext('2d')
  const gradient=ctx.createLinearGradient(955,0,1560,210)
  const hues=[355,25,60,130,178,221,284,355]
  hues.forEach((h,i)=>gradient.addColorStop(i/7,'hsl('+h+' 97% 53%)'))
  ctx.fillStyle=gradient
  ctx.fillRect(0,0,c.width,c.height)
  setAeroBackground(c)
}"""
photo="""async url=>{
    const img=new Image()
    img.src=url
    await img.decode()
    setAeroBackground(img)
}"""

def switch(p,name):
    if name=='checker': key(p,'b')
    elif name=='rainbow': draw(p,rainbow)
    elif name=='sky': draw(p,'('+photo+')("assets/aero-bg.png")')
    elif name=='dropped-image':
        file(p,media/'still.png')
        draw(p,"""()=>{
            const dt=new DataTransfer()
            dt.items.add(upload)
            window.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,cancelable:true}))
        }""")
        p.wait_for_timeout(350)
    else: draw(p,'('+pattern+')("'+name+'")')

def capture(run,case,parts=False,video=False):
    w,h,dpr=sizes[case]
    out=output/run/case
    out.mkdir(exist_ok=True,parents=True)
    base=run=='before'
    with session(saved if base else root/'public',width=w,height=h,dpr=dpr) as (p,origin,history,errors):
        def go(suffix=''):
            p.goto(origin+'/index.html'+suffix)
            if suffix: p.wait_for_function("window.ready||window.failure")
            else: ready(p)
            assert not p.evaluate('window.failure')
            status=p.evaluate('window.ready')
            assert '3090 Ti' in status['gpu'] and not status['glError'] and status['dpr']==dpr,status
            check_layout(p,w,h,dpr)
            print(run,case,status,flush=True)
            return status
        state=go()
        def save(name):
            if parts:
                return p.screenshot(path=out/(name+'.png'),clip=dict(x=1024,y=25,width=454,height=78))
            return shot(p,out,name)
        save('browser')
        for name in sources:
            switch(p,name)
            save(name)
        if video:
            start(p,'long.webm')
            p.wait_for_function("!playing.paused && playing.currentTime>.3 && playing.readyState>=2")
            result=speed(p,out)
            assert result['draws']>=235 and result['completeMs']['p95']<1000/24
            for idx in range(3):
                assert p.evaluate('!playing.paused')
                save('video-'+str(idx))
                p.wait_for_timeout(280)
        key(p,'Escape')
        if video:
            assert p.evaluate('!playing.paused')
            p.evaluate('playing.pause();URL.revokeObjectURL(playing.src)')
        save('after-escape')
        identical(out/'browser.png',out/'after-escape.png')
        if not parts:
            p.reload()
            ready(p)
            identical(out/'browser.png',save('reload'))
        if case=='native' and base:
            go('?pass=panels')
            for name in ['checker','white','black','red','yellow','rainbow','sky']:
                switch(p,name)
                save('under-'+name)
        assert not errors,errors
        assert not p.evaluate('window.failure')
        assert not p.evaluate("document.querySelector('canvas').getContext('webgl2').getError()")
        assert all(u.startswith((origin+'/','blob:'+origin+'/')) and 'reference' not in u for u in history)
        (out/'log.json').write_text(json.dumps(dict(status=state,requests=history,errors=errors),indent=2))
        print('OK',run,case,flush=True)

if __name__=='__main__':
    run=sys.argv[1]
    for case in [arg for arg in sys.argv[2:] if not arg.startswith('--')] or ['native','mac-size']:
        capture(run,case,'--parts' in sys.argv,'--video' in sys.argv)
