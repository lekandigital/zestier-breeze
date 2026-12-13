"""Check that the search focus and entered text never tint the glass underneath."""
import sys
from fix1 import page, sizes, pixels, pattern, draw, key, write
from stream import root, start
from PIL import Image
import numpy as np
out=root/'artifacts'/sys.argv[1]/'focus'
with page(out,sizes['native']) as p:
 field=p.locator('#search input')
 board=Image.new('RGB',(370*3,70*8),'#052957')
 measures={}
 for i,bg in enumerate(['sky','checker','white','black','yellow','red','color','video']):
  if bg=='video':start(p,'long.webm')
  elif bg=='checker':key(p,'b')
  elif bg!='sky':draw(p,'('+pattern+')("'+bg+'")')
  def shot(label,k):
   p.mouse.move(2,2)
   p.wait_for_timeout(180)
   f=out/(bg+'-'+label+'.png')
   p.screenshot(clip=dict(x=1035,y=28,width=370,height=67),path=f)
   board.paste(Image.open(f),(370*k,i*70))
   return pixels(f)
  idle=shot('idle',0)
  field.click()
  focus=shot('focus',1)
  p.keyboard.type('Blue')
  typed=shot('typed',2)
  assert field.input_value()=='Blue'
  p.mouse.click(2,2)
  p.wait_for_timeout(200)
  f=out/(bg+'-blur.png')
  p.screenshot(clip=dict(x=1035,y=28,width=370,height=67),path=f)
  blurred=pixels(f)
  if bg!='video':
   delta=[int(np.abs(idle-v)[22:47,170:328].max()) for v in (focus,typed,blurred)]
   assert not any(delta), (bg,delta)
   measures[bg]=delta
  field.click()
  p.keyboard.press('Enter')
  p.keyboard.press('Escape')
  assert not field.input_value()
  p.mouse.click(2,2)
 board.save(out/'contact.png')
 write(out,'contrast',measures)
 print(measures)
