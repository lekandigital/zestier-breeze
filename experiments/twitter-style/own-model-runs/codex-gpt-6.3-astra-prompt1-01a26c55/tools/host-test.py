"""A same-origin parent supplies its own DOM elements to an embedded scene."""
from capture import session, root
from stream import file, media
from fix1 import output, identical, sizes
import json, sys

host="""<!DOCTYPE html>
<style>body{margin:0}iframe{display:block;width:100vw;height:100vh;border:none}</style>
<iframe src="index.html" onload="supply(this.contentWindow)"></iframe>
<script>
function supply(w) {
  window.aero=w
  window.source=document.createElement('canvas')
  source.width=1535
  source.height=1024
  window.fill=function(color){
    const g=source.getContext('2d')
    g.fillStyle=color
    g.fillRect(0,0,source.width,source.height)
    aero.setAeroBackground(source)
  }
  fill('black')
}
</script>"""

def run(case):
    folder=output/('host' if case=='native' else 'host-'+case)
    folder.mkdir(exist_ok=True)
    w,h,dpr=sizes[case]
    with session(width=w,height=h,dpr=dpr) as (page,origin,requests,errors):
        page.route(origin+'/parent.html',lambda r:r.fulfill(content_type='text/html',body=host))
        page.goto(origin+'/parent.html')
        page.wait_for_function("window.aero && (aero.ready||aero.failure)")
        assert not page.evaluate("aero.failure")
        def verify(name,ref):
            page.screenshot(path=folder/(name+'.png'))
            identical(folder/(name+'.png'),output/case/(ref+'.png'))
        def changed(code):
            first=page.evaluate('aero.ready.frames')
            page.evaluate(code)
            page.wait_for_function("frame=>aero.ready.frames>frame",arg=first)
        verify('onload','black')
        changed("fill('white')")
        verify('canvas','white')
        file(page,media/'still.png')
        changed("""async ()=>{
            window.photo=new Image()
            photo.src=URL.createObjectURL(upload)
            await photo.decode()
            aero.setAeroBackground(photo)
        }""")
        verify('image','dropped-image')
        page.evaluate('URL.revokeObjectURL(photo.src)')
        file(page,media/'motion.webm')
        page.evaluate("""async ()=>{
            window.playing=document.createElement('video')
            playing.loop=true
            playing.muted=true
            playing.src=URL.createObjectURL(upload)
            await playing.play()
            aero.setAeroBackground(playing)
        }""")
    
        data=page.evaluate("""async ()=>{
            const n=240
            const stamps=[], calls=[], draws=[]
            const t0=performance.now()
            let active=true,frames=aero.ready.frames
            Object.defineProperty(aero.ready,'frames',{configurable:true,get(){return frames},set(value){
                frames=value
                if(active)draws.push(performance.now()-t0)
            }})
            const mark=(t,frame)=>{
                if(!active)return
                const q=playing.getVideoPlaybackQuality()
                stamps.push([performance.now()-t0,frame.mediaTime,frame.presentedFrames,q.totalVideoFrames,q.droppedVideoFrames])
                playing.requestVideoFrameCallback(mark)
            }
            playing.requestVideoFrameCallback(mark)
            const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms))
            await sleep(1200)
            const start=performance.now(), before=aero.ready.frames
            const videoFrames=stamps.length
            const dropped=playing.getVideoPlaybackQuality().droppedVideoFrames
            for(let i=0;i<n;i++){
                calls.push(performance.now()-t0)
                aero.setAeroBackground(playing)
                await sleep(start+1000*(i+1)/24-performance.now())
            }
            active=false
            Object.defineProperty(aero.ready,'frames',{configurable:true,value:frames,writable:true})
            return {calls:n,elapsed:performance.now()-start,draws:aero.ready.frames-before,callbacks:stamps.length-videoFrames,
                drops:playing.getVideoPlaybackQuality().droppedVideoFrames-dropped,initialDropped:dropped,
                timestamps:{stamps,calls,draws}}
        }""")
        (folder/'timing.json').write_text(json.dumps(data.pop('timestamps'))+'\n')
        print(case,data,flush=True)
        assert data['draws']>=235 and abs(data['draws']-data['callbacks'])<=1,data
        page.screenshot(path=folder/'video.png')
        changed('aero.setAeroBackground(null)')
        assert page.evaluate('!playing.paused')
        page.evaluate('playing.pause(); URL.revokeObjectURL(playing.src)')
        verify('reset','browser')
        assert not page.evaluate('aero.failure') and not errors,errors
        data.update(onload=True,canvas=True,image=True,callerOwnsPlayback=True,reset=True)
        (folder/'report.json').write_text(json.dumps(data,indent=2)+'\n')
        print('Verified frame-hosted API with parent-owned sources.')
    

if __name__=='__main__':
    if len(sys.argv)>1:
        output=root/'artifacts'/sys.argv[1]
    run('native')
    run('mac-size')
