"""Measure HTML hit centres, keyboard focus, hover and down states."""
from fix1 import page, sizes, shot, write, pixels
from stream import root
from PIL import Image, ImageDraw
import sys, numpy as np
out=root/'artifacts'/sys.argv[1]/'pointer'
with page(out,sizes['native']) as p:
 p.set_default_timeout(8000)
 nodes=p.evaluate("""()=>[...document.querySelectorAll('button,input:not([hidden]),textarea')].map(el=>{
 const b=el.getBoundingClientRect(), x=b.x+b.width/2,y=b.y+b.height/2
 return {name:el.ariaLabel, bounds:[b.x,b.y,b.width,b.height],hit:el.contains(document.elementFromPoint(x,y))}
 })""")
 assert all(i['hit'] and i['name'] for i in nodes),[i for i in nodes if not i['hit'] or not i['name']]
 write(out,'centres',nodes)
 buttons=['Notifications','Compose','Post','Like','Photography options','More topics','Background settings']
 table=Image.new('RGB',(940,len(buttons)*94+45),'#23384a')
 pen=ImageDraw.Draw(table)
 for j,t in enumerate(['Idle','Hover','Pointer down']):pen.text((177+j*252,10),t)
 for i,name in enumerate(buttons):
  x,y,w,h=next(a['bounds'] for a in nodes if a['name']==name)
  selected=p.get_by_role('button',name=name,exact=True).first
  clip=(int(x)-6,int(y)-6,int(x+w)+6,int(y+h)+6)
  pen.text((8,74+i*94),name)
  ims=[Image.open(out/'browser.png').crop(clip)]
  selected.hover()
  for state in ('hover','press'):
   if state=='press':p.mouse.down()
   p.wait_for_timeout(145)
   selected.screenshot(path=out/(name+'-'+state+'.png'))
   frame=Image.open(out/(name+'-'+state+'.png'))
   ims.append(frame)
  assert np.abs(np.asarray(ims[1],float)-np.asarray(ims[2],float)).max()>5, name
  for j,im in enumerate(ims):
   im.thumbnail((242,90))
   table.paste(im,(175+j*252,57+i*94))
  p.mouse.move(3,3)
  p.mouse.up()
  p.wait_for_timeout(150)
 table.save(out/'states.png')
 p.mouse.click(10,10)
 p.keyboard.press('Tab')
 focused=p.evaluate('document.activeElement.ariaLabel')
 assert focused and p.evaluate("document.activeElement.matches(':focus-visible')")
 shot(p,out,'focus')
 print(len(nodes),'labeled centres are hittable and hover/press checks passed.')

