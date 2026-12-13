from capture import *
out=root/'artifacts/fix1'/sys.argv[1]
out.mkdir(exist_ok=True,parents=True)
with session(width=int(sys.argv[2]),height=int(sys.argv[3]),dpr=float(sys.argv[4])) as (p,origin,h,e):
 p.set_default_timeout(18000)
 p.goto(origin+'/index.html')
 p.wait_for_function('window.ready || window.failure')
 print(p.evaluate("window.ready||window.failure"),flush=True)
 def shot(n):
  p.wait_for_timeout(160)
  assert not e
  p.screenshot(path=out/(n+'.png'))
 shot('browser')
 p.keyboard.press('b')
 p.wait_for_function('window.failure||ready.frames>1')
 shot('checker')
 p.keyboard.press('b')
 p.evaluate("""()=>{let c=window.test=document.createElement('canvas');c.width=1535;c.height=1024;window.ctx=c.getContext('2d')}""")
 for name in ['black','white','color']:
  p.evaluate("""name=>{
    if(name!=='color'){ctx.fillStyle=name;ctx.fillRect(0,0,1535,1024)}
    else{
      let grd=ctx.createLinearGradient(0,60,1535,823);
      ['#f00','#ff7b00','#ffe800','#0c6','#09e','#00f','#60b','#f24'].forEach((color,i)=>grd.addColorStop(i/7,color))
      ctx.fillStyle=grd;ctx.fillRect(0,0,1535,1024);
      for(let x=-125;x<1540;x+=124)for(let y=0;y<1200;y+=117){
        ctx.fillStyle=(x+y)%2===0?'rgba(20,0,40,.58)':'rgba(255,255,185,.55)';
        ctx.beginPath();ctx.arc(x+y*.11,y,43,0,Math.PI*2);ctx.fill();
      }
    }
    setAeroBackground(test);
  }""",name)
  shot(name)
 print(p.evaluate('ready'),e)
