"""Exercise real pointer, text, focus and keyboard interactions in Chromium."""
from fix1 import page, sizes, write, ready, check_layout, inputs, pattern, draw, identical, key, shot
from stream import start, speed, media, root
from PIL import Image,ImageDraw
import json, sys, time, base64
output=root/'artifacts'/sys.argv[1]

def sheet(folder,files,name,columns=4):
 rows=(len(files)+columns-1)//columns
 canvas=Image.new('RGB',(columns*366,rows*234),'#18304a')
 draw=ImageDraw.Draw(canvas)
 for i,f in enumerate(files):
  with Image.open(f) as im:
   im.thumbnail((360,210))
   x=i%columns*366;y=i//columns*234
   canvas.paste(im,(x+3,y))
   draw.text((x+3,y+212),f.stem,fill='white')
 canvas.save(folder/(name+'.jpg'),quality=92)

def play(size,all_tests):
 out=output/size/'interactions'
 with page(out,sizes[size]) as p:
  p.set_default_timeout(4500)
  records=[];shots=[]
  client=p.context.new_cdp_session(p)
  def record(label):
   name=f"{len(shots):02d}-"+label
   p.wait_for_timeout(180)
   # Intermediate state captures use fast lossless PNG encoding.
   png=client.send('Page.captureScreenshot',dict(format='png',optimizeForSpeed=True))
   path=out/(name+'.png')
   path.write_bytes(base64.b64decode(png['data']))
   shots.append(path)
   records.append(dict(state=label,focus=p.evaluate("document.activeElement.ariaLabel || document.activeElement.id"),
                       dialog=p.locator('#popup h2').all_text_contents()))
   print(size,label,flush=True)
  def button(label,scope=p):
   return scope.get_by_role('button',name=label,exact=True)
  def click(label,scope=p):button(label,scope).click()
  press=p.keyboard.press
  def dismiss():
   press('Escape')
   assert not p.locator('.popover').count()
  def typeIt(text):p.keyboard.type(text,delay=8)
  feed=p.locator('#feed');row=feed.locator('article');first=row.first; nav=p.locator('nav')
  assert row.count()==4 and not p.locator('#art').inner_text().strip()
  assert p.locator('button').evaluate_all("nodes=>nodes.every(n=>n.ariaLabel || n.textContent.trim())")
  press('Tab')
  assert p.evaluate('document.activeElement.ariaLabel')=='Aero home'
  record('keyboard')
  press('Enter')
  for label in ['Search','Notifications','Messages','Explore','Bookmarks','Lists','Communities','Premium','Profile','More','Home']:
   click(label,nav)
   assert button(label,nav).get_attribute('aria-current')=='page'
   if label=='Messages':
    p.get_by_label('Message',exact=True).click();typeIt('Be back by nine');press('Enter')
    assert 'Be back by nine' in feed.inner_text()
   if label=='Lists':
    click('Liked');click('Return home');click('Lists',nav)
   if label=='Premium':
    click('Reduce motion');click('Reduce motion')
   record('nav-'+label)
   if label=='More':dismiss()
  for label in ['View notifications','Your account','Account options']:
   click(label);record(label.replace(' ','-'))
  click('Profile',p.locator('#popup'));click('Aero home')
  for i in range(3 if all_tests else 1):
   article=row.nth(i)
   click('View profile',article);record('profile-'+str(i));dismiss()
   for label in ['Like','Repost']:
    item=button(label,article);item.click()
    assert item.get_attribute('aria-pressed')=='true'
   record('reacted-'+str(i))
   click('View activity',article);record('stats-'+str(i));dismiss()
   for label in ['Like','Repost']:
    item=button(label,article);item.click()
    assert item.get_attribute('aria-pressed')=='false'
   click('Share',article);record('share-'+str(i))
   if i==0:
    click('Copy text')
    p.wait_for_selector('#popup',state='detached')
   else:click('Close')
   click('Reply',article);typeIt('Blue moon');record('reply-'+str(i))
   click('Reply',p.locator('#popup'))
   assert button('Reply',article).inner_text()=='1'
   click('Reply',article);assert 'Blue moon' in p.locator('#popup').inner_text();dismiss()
  for i in range(4):
   click('Post options',row.nth(i));record('options-'+str(i))
   if i==0:click('Bookmark')
   else:dismiss()
  click('Bookmarks',nav);assert row.count()==1
  click('Post options',first);click('Remove bookmark');assert row.count()==0
  click('Home',nav)
  click('Post options',row.nth(3));click('Hide post');assert row.count()==3
  click('More',nav);click('Hidden posts',p.locator('#popup'))
  click('Restore post 4');assert row.count()==4
  click('Featured card');record('feature');click('Explore topics',p.locator('#popup'))
  click('Aero home')
  for i,t in enumerate(['Photography','Design','Nature','Travel']):
   click(t+' options');record('topic-'+t)
   if i==0: click('Save topic')
   elif i==3:click('Dismiss')
   else:dismiss()
  click('More topics');record('more-topics')
  click('Restore dismissed topics');assert button('Travel options').is_visible()
  click('More topics');click('Saved topics',p.locator('#topics'))
  assert 'Photography' in feed.inner_text()
  click('More topics');click('Home',nav)
  click('Background settings');record('settings')
  press('ArrowDown');press('Enter')
  p.wait_for_timeout(200)
  assert not p.locator('#popup').count()
  record('checker')
  click('Compose')
  assert p.evaluate("document.activeElement.id")=='composer'
  typeIt('Blue bird')
  record('typing')
  press('Escape');assert p.locator('#composer').input_value()==''
  typeIt('Bob builds bubbles');click('Post')
  assert row.count()==5 and 'Bob builds bubbles' in first.inner_text()
  click('Like',first);record('posted')
  click('Search',nav);typeIt('bub');press('Enter')
  assert row.count()==1
  record('results');press('Escape')
  assert p.locator('#search input').input_value()=='' and row.count()==5
  typeIt('zebra');click('Submit search')
  assert row.count()==0;record('no-results')
  press('Escape')
  click('Background settings');dismiss()
  click('Background settings');click('Original wallpaper')
  record('reset')
  if all_tests:
   for i in range(5):
    click('Compose');typeIt('Another post '+str(i));press('Control+Enter')
   p.mouse.move(700,628);p.mouse.wheel(0,742);p.wait_for_timeout(300)
   assert feed.evaluate('el=>el.scrollTop>300')
   record('scroll')
   click('Aero home')
   field=p.locator('#search input')
   field.click();typeIt('B');assert field.input_value()=='B'
   press('Escape')
   p.locator('#settings').click();p.mouse.click(1,1);assert not p.locator('#popup').count()
   for w,h in [(1280,720),(960,1280),(1535,1024)]:
    p.set_viewport_size(dict(width=w,height=h))
    p.wait_for_function('([w,h])=>ready.width===w&&ready.height===h',arg=[w,h])
    check_layout(p,w,h,1)
    click('Background settings');record('resize-'+str(w));dismiss()
  p.mouse.move(1,1)
  p.reload();ready(p)
  identical(out/'browser.png',shot(p,out,'clean-reload'))
  write(out,'interactions',records)
  for n in range(0,len(shots),16):sheet(out,shots[n:n+16],'contact-'+str(n//16))

def backgrounds(size,perf):
 out=output/size
 with page(out,sizes[size]) as p:
  if size in ['native','mac-size']:inputs(p,out,sizes[size])
  else:
   for name in ['white','black','color']:
    draw(p,'('+pattern+')("'+name+'")')
    shot(p,out,name)
  for name in ['red','yellow','color']:
   draw(p,'('+pattern+')("'+name+'")')
   shot(p,out,name)
  p.locator('#composer').click()
  p.keyboard.type('Water and light')
  p.locator('#post').click()
  p.locator('#settings').click()
  shot(p,out,'color-menu')
  p.keyboard.press('Escape')
  start(p,'long.webm')
  p.wait_for_timeout(450)
  shot(p,out,'playing')
  p.locator('#audience').click()
  shot(p,out,'video-menu')
  if perf:
   # Send the same DOM video 240 times with an open popover and published post.
   speed(p,out,240)
  sheet(out,[out/(k+'.png') for k in ['browser','white','black','red','yellow','color','color-menu','video-menu']],'contact')

for size in sys.argv[2:] or ['native','mac-size','portrait','small']:
 if size=='all-media':
  for case in ['native','mac-size','portrait','small']:backgrounds(case,case in ['native','mac-size'])
 elif size.startswith('media-'):backgrounds(size[6:],False)
 else:play(size,size=='native')

