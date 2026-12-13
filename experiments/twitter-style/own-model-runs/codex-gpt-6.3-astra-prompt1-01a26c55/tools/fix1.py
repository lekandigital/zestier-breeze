"""Capture all desktop, media and regression cases. Run via tools/check-live."""
from pathlib import Path
from capture import session, snap, root
from stream import start, file, speed, media
from parity import compare
import numpy as np
from PIL import Image
import sys, json, hashlib
from urllib.parse import urlparse
from contextlib import contextmanager

output=root/'artifacts/fix1'
saved=Path.home()/'aero-glass-runs-2026-12-12/before-fix1/public'
original=root/'public/assets/aero-bg.png'
sizes={'native':(1535,1024,1),'mac-size':(1800,1001,2),'retina':(1535,1024,2),
 'portrait':(800,1200,2),'small':(640,414,1),'wide':(2150,800,1),'phone':(390,844,2)}
def write(folder,name,data):
 (folder/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
def pixels(f):
 return np.asarray(Image.open(f).convert('RGB'),dtype='int16')
def identical(a,b):
 assert np.array_equal(pixels(a),pixels(b)),(a,b)
def ready(p):
 p.wait_for_function("window.ready||window.failure")
 assert not p.evaluate('window.failure')
 p.evaluate('document.fonts.ready')
def draw(p,js):
 old=p.evaluate('window.ready.frames')
 p.evaluate(js)
 p.wait_for_function("f=>window.failure||ready.frames>f",arg=old)
 assert not p.evaluate('window.failure')
def key(p,k):
 old=p.evaluate('ready.frames')
 p.keyboard.press(k)
 p.wait_for_function("f=>window.failure||ready.frames>f",arg=old)
def shot(p,out,name):
 assert not p.evaluate("window.failure")
 f=out/(name+'.png')
 p.screenshot(path=f,animations='disabled')
 return f

@contextmanager
def page(out,size):
 out.mkdir(exist_ok=True,parents=True)
 w,h,dpr=size
 with session(width=w,height=h,dpr=dpr) as (p,origin,history,errors):
  # Only the harness observes file ownership and playback.
  p.add_init_script("""()=>{
   const play=HTMLMediaElement.prototype.play,create=URL.createObjectURL,revoke=URL.revokeObjectURL;
   window.urls=new Set();
   URL.createObjectURL=function(o){const u=create(o);urls.add(u);return u};
   URL.revokeObjectURL=function(u){urls.delete(u);revoke(u)};
   HTMLMediaElement.prototype.play=function(){window.lastVideo=this;return play.call(this)};
  }""".replace('()=>{','(()=>{',1)+')()')
  p.goto(origin+'/index.html')
  ready(p)
  state=p.evaluate('window.ready')
  print(out.name,state,flush=True)
  assert '3090 Ti' in state['gpu'] and not state['glError'] and state['dpr']==dpr
  check_layout(p,w,h,dpr)
  p.screenshot(path=out/'browser.png')
  assert Image.open(out/'browser.png').size==(w*dpr,h*dpr)
  yield p
  assert not errors and not p.evaluate('window.failure'),errors
  assert not p.evaluate("document.querySelector('canvas').getContext('webgl2').getError()")
  assert all(u.startswith((origin+'/','blob:'+origin+'/')) and 'reference' not in u for u in history)
  write(out,'log',dict(status=state,requests=history,errors=errors))

def check_layout(p,w,h,dpr):
 pos=p.evaluate("""()=>{
  const c=document.querySelector('canvas'),s=document.querySelector('.art').getBoundingClientRect();
  const g=document.querySelector('#settings').getBoundingClientRect();
  return [c.width,c.height,s.left,s.top,s.width,s.height,g.left+g.width/2,g.top+g.height/2,visualViewport.scale,devicePixelRatio];
 }""")
 scale=min(w/1535,h/1024)
 x,y=(w-1535*scale)/2,(h-1024*scale)/2
 goal=[w*dpr,h*dpr,x,y,1535*scale,1024*scale,x+1435.39*scale,y+63.17*scale,1,dpr]
 assert max(abs(a-b) for a,b in zip(pos,goal))<.5,(pos,goal)
 return goal[6:8]

pattern="""name=>{
 let c=window.pattern;
 if(!c){
   c=window.pattern=document.createElement('canvas');c.width=1535;c.height=1024;
 }
 const ctx=c.getContext('2d');
 if(name==='color'){
  let grd=ctx.createLinearGradient(0,60,1535,823);
  ['#f00','#ff7b00','#ffe800','#0c6','#09e','#00f','#60b','#f24'].forEach((color,i)=>grd.addColorStop(i/7,color));
  ctx.fillStyle=grd;ctx.fillRect(0,0,1535,1024);
  for(let x=-125;x<1540;x+=124)for(let y=0;y<1200;y+=117){
    ctx.fillStyle=(x+y)%2===0?'rgba(20,0,40,.58)':'rgba(255,255,185,.55)';
    ctx.beginPath();ctx.arc(x+y*.11,y,43,0,Math.PI*2);ctx.fill();
  }
 }else{ctx.fillStyle=name;ctx.fillRect(0,0,c.width,c.height)}
 setAeroBackground(c);
}"""

def drop(p,path):
 file(p,path)
 draw(p,"""()=>{
   const dataTransfer=new DataTransfer();
   dataTransfer.items.add(upload);
   for(const type of ['dragover','drop']){
     const event=new DragEvent(type,{dataTransfer,bubbles:true,cancelable:true});
     document.querySelector('canvas').dispatchEvent(event);
     if(!event.defaultPrevented)throw new Error('native navigation not prevented');
   }
 }""")
 # A blob may still be decoding at the first redraw.
 p.wait_for_function("""()=>upload.type.startsWith('video/')?
   !!window.lastVideo && lastVideo.readyState>=2 && !lastVideo.paused :
   performance.getEntriesByType('resource').some(e=>e.name.startsWith('blob:')) || urls.size>0""")
 p.wait_for_timeout(300)

def inputs(p,out,size):
 orig=out/'browser.png'
 key(p,'b')
 check=shot(p,out,'checker')
 key(p,'b')
 identical(orig,shot(p,out,'after-B'))
 for name in ['black','white','color']:
  draw(p,'('+pattern+')("'+name+'")')
  shot(p,out,name)
 key(p,'b')
 identical(check,shot(p,out,'checker-over-color'))
 key(p,'b')
 identical(out/'color.png',shot(p,out,'color-restored'))
 draw(p,'setAeroBackground(null)')
 identical(orig,shot(p,out,'after-null'))
 # Use the real transformed button and Playwright's file chooser event.
 x,y=check_layout(p,*size)
 p.mouse.click(x,y)
 with p.expect_file_chooser() as chooser: p.get_by_role('button',name='Choose a file',exact=True).click()
 p.mouse.move(2,2)
 chooser.value.set_files(media/'still.png')
 p.wait_for_function('urls.size===1')
 p.wait_for_timeout(320)
 picker=shot(p,out,'picker')
 drop(p,media/'still.png')
 still=shot(p,out,'dropped-image')
 identical(picker,still)
 assert np.abs(pixels(still)-pixels(orig)).mean()>25
 # Test the element API, including a source whose load arrives asynchronously.
 draw(p,"""()=>{
  let img=window.photo=new Image();setAeroBackground(img);img.src=URL.createObjectURL(upload);
 }""")
 p.evaluate("photo.decode()")
 p.wait_for_timeout(125)
 identical(still,shot(p,out,'image-element'))
 p.evaluate('URL.revokeObjectURL(photo.src)')
 draw(p,"""()=>{
  let img=window.slow=new Image();
  setAeroBackground(img);setAeroBackground(null);
  img.src='assets/checkerboard.png';
 }""")
 p.evaluate('slow.decode()')
 p.wait_for_timeout(80)
 identical(orig,shot(p,out,'cancel-pending'))
 drop(p,media/'motion.webm')
 p.wait_for_function('lastVideo.readyState>=2 && lastVideo.currentTime>0 && !lastVideo.paused')
 state=p.evaluate('[lastVideo.muted,lastVideo.loop,lastVideo.videoWidth,lastVideo.videoHeight,urls.size]')
 assert state==[True,True,1920,1080,1],state
 # Validate actual playback separately from the images, since a full
 # screenshot on a busy machine can take exactly one loop of the clip.
 p.evaluate("new Promise(resolve=>lastVideo.requestVideoFrameCallback(()=>lastVideo.requestVideoFrameCallback(()=>resolve())))")
 p.evaluate("lastVideo.pause()")
 def sample_frame(time,name):
  p.evaluate("""t=>new Promise(resolve=>{
    lastVideo.addEventListener('seeked',()=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())),{once:true});
    lastVideo.currentTime=t;
  })""",time)
  return shot(p,out,name)
 v1=sample_frame(.35,'dropped-video')
 v2=sample_frame(1.45,'dropped-video-next')
 assert np.abs(pixels(v1)-pixels(v2)).mean()>3
 p.evaluate('lastVideo.currentTime=lastVideo.duration-.18;lastVideo.play()')
 p.wait_for_function('!lastVideo.seeking && lastVideo.currentTime<1 && !lastVideo.paused')
 key(p,'b')
 identical(check,shot(p,out,'checker-over-video'))
 key(p,'b')
 p.wait_for_function('!lastVideo.paused && lastVideo.readyState>=2')
 p.wait_for_timeout(260)
 v3=shot(p,out,'resumed-video')
 assert np.abs(pixels(v3)-pixels(check)).mean()>25
 key(p,'Escape')
 identical(orig,shot(p,out,'after-escape'))
 assert p.evaluate('lastVideo.paused && urls.size===0')
 write(out,'input',dict(droppedVideo=state,videoFrameMAE=float(np.abs(pixels(v1)-pixels(v2)).mean()),
  settings=[x,y],sameImageFromPickerDropAndAPI=True,resetMatches=True,noLeakedURLs=True,looped=True))

def benchmark(p,out):
 start(p)
 r=speed(p,out)
 assert r['fps']>=23.8 and r['draws']>=.97*r['n'] and r['completeMs']['p95'] < 1000/24,r['completeMs']
 shot(p,out,'playing')
 draw(p,'setAeroBackground(null)')
 assert p.evaluate('!playing.paused')
 p.evaluate('playing.pause();URL.revokeObjectURL(playing.src)')
 identical(out/'browser.png',shot(p,out,'video-reset'))

def run(name):
 out=output/name
 size=sizes[name]
 with page(out,size) as p:
  if name in ['native','mac-size']:
   inputs(p,out,size)
   benchmark(p,out)
   if name=='native':
    for w,h in [(1280,720),(960,1280),size[:2]]:
     p.set_viewport_size(dict(width=w,height=h))
     p.wait_for_function('([w,h])=>ready.width===w&&ready.height===h',arg=[w,h])
     check_layout(p,w,h,1)
     ready(p)
     shot(p,out,'resize-'+str(w))
    identical(out/'browser.png',out/'resize-1535.png')
    assert compare(name,images=True)['aboveOne']==0
   p.reload();ready(p)
   identical(out/'browser.png',shot(p,out,'clean-reload'))
  elif name=='retina':
   key(p,'b');shot(p,out,'checker')
   key(p,'Escape')
   identical(out/'browser.png',shot(p,out,'after-escape'))
  elif name in ['portrait','phone','wide']:
   draw(p,'('+pattern+')("color")')
   shot(p,out,'color')
 print('OK',name,flush=True)
def layers():
 for base in [True,False]:
  with session(saved if base else root/'public') as sess:
   for stage in ('','wall','frame','panels','corners','controls','search','accents'):
    target=output/('before' if base else 'layers')/stage
    snap(sess,target,query='?pass='+stage if stage else '')
    if not base: assert compare('layers',stage,images=True)['aboveOne']==0
if __name__=='__main__':
 for name in sys.argv[1:] or list(sizes):
  if name=='layers':layers()
  else:run(name)
