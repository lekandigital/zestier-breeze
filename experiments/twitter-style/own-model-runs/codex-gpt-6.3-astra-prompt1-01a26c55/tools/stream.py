from capture import *
media=root/'artifacts/fix1/media'
def file(p,path):
 p.evaluate("""()=>{let f=document.createElement('input');f.id='testFile';f.type='file';f.hidden=true;document.body.append(f)}""")
 p.locator('#testFile').set_input_files(path)
 p.evaluate("""()=>{window.upload=document.querySelector('#testFile').files[0];document.querySelector('#testFile').remove()}""")
def start(p,clip='motion.webm'):
 file(p,media/clip)
 p.evaluate("""async ()=>{
   const v=window.playing=document.createElement('video');
   v.src=URL.createObjectURL(upload);v.loop=true;v.muted=true;v.playsInline=true;
   await v.play();
   setAeroBackground(v);
 }""")
 p.wait_for_function('window.failure||ready.frames>=6')
def speed(p,out,n=240):
 r=p.evaluate((root/'tools/stream.js').read_text(),dict(n=n,fps=24))
 (out/'performance.json').write_text(json.dumps(r,indent=2))
 print({k:v for k,v in r.items() if type(v)!=list},flush=True)
 assert not r['glError']
 return r
if __name__=='__main__':
 w,h,dpr,n=map(int,sys.argv[2:6])
 out=root/'artifacts/fix1'/sys.argv[1]
 out.mkdir(exist_ok=True,parents=True)
 with session(width=w,height=h,dpr=dpr) as (p,origin,history,errors):
  p.goto(origin+'/index.html')
  p.wait_for_function("window.ready||window.failure")
  print(p.evaluate('window.ready||window.failure'),flush=True)
  start(p,sys.argv[6] if len(sys.argv)>6 else 'motion.webm')
  speed(p,out,n)
  p.screenshot(path=out/'moving.png')
  assert not errors,errors
