from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
from io import BytesIO
import numpy as np
import sys
inputs = {'shuffle':(87.25,119.8,70.3,62.4, '#1e3545'),'previous':(266.75,119.8,54.85,62.4,'#0e4460'),'pause':(469.5,104.25,75.35,93.5,'#0a3349'),'next':(687.95,119.8,54.85,62.4,'#103044'),'repeat':(863.35,119.3,62.4,63.4,'#151f24'),'mic':(2295.75,328.85,93.4,93.5,'#215278')}
if 'calc' not in sys.argv:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=str(Path.home()/'.cache/ms-playwright/chromium-1228/chrome-linux64/chrome'),args=['--disable-gpu'])
  t=b.new_page(viewport={'width':1920,'height':1080},device_scale_factor=2)
  html='<body style="margin:0;background:#10293c"><div style="position:absolute;transform-origin:top left;transform:scale(.5);width:3840px;height:2160px;"><script>'+Path('glyphs.js').read_text()+'</script>'
  for name,(x,y,w,h,col) in inputs.items():
   if name!='mic':x+=1050;y+=1730
   if name=='pause':x-=.02
   html+=f'<div style="position:absolute;background:{col};left:{int(x)-20}px;top:{int(y)-20}px;width:{w+40}px;height:{h+40}px;"><span style="position:absolute;left:{x-int(x)+20}px;top:{y-int(y)+20}px;width:{w}px;height:{h}px"><script>document.currentScript.insertAdjacentHTML("afterend",glyph("{name}"))</script></span></div>'
  t.set_content(html+'</div></body>')
  t.wait_for_timeout(70)
  pic=t.screenshot(path='work/glyphtest.png')
  b.close()
R=np.array(Image.open('references/reference.png')).astype(float)
T=np.array(Image.open('work/glyphtest.png' if 'calc' not in sys.argv else sys.argv[-1])).astype(float)
out=np.zeros((6*114,3*114,3),np.uint8)
for k,(name,(x,y,w,h,col)) in enumerate(inputs.items()):
 if name!='mic':x+=1050;y+=1730
 x=int(x+w/2)-57;y=int(y+h/2)-57
 r=R[y:y+114,x:x+114]
 t=T[y:y+114,x:x+114]
 err=t-r
 out[k*114:k*114+114]=np.hstack([r,t,np.clip(err*2+128,0,255)])
 m=r[:,:,1]>({'repeat':65,'mic':165}.get(name,92))
 print(name,np.round(abs(err[m]).mean(0),1), np.round(err[m].mean(0),1),len(err[m]))
 if name=='pause':
  print('center ref',r[57,14:50,1].astype(int))
  print('center tst',t[57,14:50,1].astype(int))
Image.fromarray(out).resize((342*2,684*2),Image.Resampling.NEAREST).save('work/glyphdiff.png')
