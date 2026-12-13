"""Check focus, drawer keys, resize while open, draft safety and overflow."""
from fix1 import page,sizes,shot,write,ready,key
from stream import root
from datetime import datetime,timedelta
import sys
output=root/'artifacts'/sys.argv[1]/'edge-cases'
with page(output,sizes['native']) as p:
 p.set_default_timeout(8000)
 press=p.keyboard.press
 def click(label):
  p.get_by_role('button',name=label,exact=True).first.click()
 def schedule():
  click('Compose');p.keyboard.type('Timed post')
  click('Schedule post')
  time=p.evaluate('''()=>{const d=new Date(Date.now()+5000);return new Date(+d-d.getTimezoneOffset()*60000).toISOString().slice(0,d.getSeconds() ? 19 : 16)}''')
  p.get_by_label('Publish at',exact=True).fill(time)
  click('Set schedule');p.locator('#post').click()
 key(p,'b')
 click('More topics')
 click('Travel options');click('Dismiss')
 assert p.get_by_text('Restore dismissed topics').is_visible()
 shot(p,output,'dismissed')
 press('Escape')
 assert not p.locator('#topics').count()
 assert p.evaluate('document.activeElement.id')=='more-topics'
 shot(p,output,'escape-checker')
 press('Escape');p.wait_for_timeout(120)
 click('Background settings')
 p.set_viewport_size(dict(width=732,height=1024));p.wait_for_function('ready.width===732')
 p.wait_for_timeout(200)
 spot=p.locator('#settings').bounding_box();menu=p.locator('#popup').bounding_box()
 assert abs(menu['y']-spot['y']-spot['height']-8)<1,(spot,menu)
 shot(p,output,'reposition')
 click('Close')
 p.set_viewport_size(dict(width=1535,height=1024))
 p.wait_for_function('ready.width===1535')
 schedule();click('Messages');p.get_by_label('Message',exact=True).click()
 p.keyboard.type('A note in progress')
 p.wait_for_timeout(5400)
 assert p.get_by_label('Message',exact=True).input_value()=='A note in progress'
 shot(p,output,'kept-note')
 click('Home');assert p.locator('article').count()==5
 schedule()
 draft=p.locator('#search input')
 draft.click();p.keyboard.type('Keep Bob')
 p.wait_for_timeout(5400)
 assert draft.input_value()=='Keep Bob' and p.locator('article').count()==6
 assert p.evaluate('document.activeElement===document.querySelector("#search input")')
 shot(p,output,'kept-search')
 press('Escape')
 click('Compose');p.keyboard.type('With a long location')
 click('Add location');p.keyboard.type('B'*80)
 click('Save location');p.locator('#post').click()
 assert p.locator('#feed').evaluate('e=>e.scrollWidth===e.clientWidth')
 shot(p,output,'long-location')
 schedule()
 p.locator('article').first.get_by_role('button',name='Reply',exact=True).click()
 p.keyboard.type('My reply draft')
 p.wait_for_timeout(5350)
 assert p.get_by_label('Write a reply',exact=True).input_value()=='My reply draft'
 assert p.locator('article').count()==8
 shot(p,output,'kept-reply')
 press('Escape')
 write(output,'cases',dict(escapeDrawer=True,resizePopup=True,scheduledPosts=3,notes=True,search=True,reply=True,longLocation=True))
 print('Passed scheduled delivery during edits, overflow, resize and Escape priority.')

