from pathlib import Path
from playwright.sync_api import expect
import numpy as np,base64,json,time
from PIL import Image
media=Path(__file__).resolve().parent/'media'
def run(browser,p,out,pageFor,capture):
 report=[]
 def ok(test,*data):
  print('PASS',test,*data,flush=True);report.append([test,*data])
  (out/'checks.json').write_text(json.dumps(report,indent=2))
 def shot(name,page=None,delay=90):
  page=page or p
  page.wait_for_timeout(delay)
  page.screenshot(path=str(out/(name+'.png')),scale='css',timeout=12000)
 def pic(name):return np.array(Image.open(out/(name+'.png'))).astype(float)
 def bounds(q,page=None):return (page or p).locator(q).bounding_box()
 def val(page=None):return float((page or p).get_attribute('#seek','aria-valuenow'))
 def playing(page=None):return (page or p).get_attribute('#play','aria-label')=='Pause'
 def click(q,page=None):
  a=page or p;a.locator(q).click();a.wait_for_timeout(75)
 def selected(kind='track'):return int(p.locator('.'+kind+'[aria-current="true"]').get_attribute('data-index'))
 def press(k):p.keyboard.press(k);p.wait_for_timeout(80)
 def visibleLabel(q):return p.locator(q).text_content()
 def scroll(q,page=None):return (page or p).locator(q).evaluate('(e)=>e.scrollTop')
 def scrollMouse(x,y,dy,page=None):
  a=page or p;a.mouse.move(x,y);a.mouse.wheel(0,dy);a.wait_for_timeout(300)
 def reset():
  p.mouse.move(4,4);p.reload(wait_until='load');p.wait_for_selector('html[data-ready=true]');p.wait_for_timeout(180)
 reset()
 assert not playing() and val()==54 and selected()==11 and selected('cue')==3
 assert visibleLabel('#elapsed')=='0:54' and visibleLabel('#duration')=='2:46'
 for s,v in [('shuffle','true'),('repeat','false'),('mic','true')]:assert p.get_attribute('#'+s,'aria-pressed')==v
 assert p.get_by_role('button',name='Play',exact=True).count()==1
 assert p.get_by_role('slider',name='Playback position').count()==1
 assert p.get_by_role('button').count()==25
 for k in ['#shuffle','#previous','#next','#repeat','#mic','#play']:
  assert p.locator(k).get_attribute('aria-label')
 assert p.evaluate("document.elementFromPoint(544,383).closest('button')===null")
 ok('Initial moment and accessibility tree')
 p.mouse.move(779,940);shot('hover')
 p.mouse.down();shot('pressed')
 p.mouse.up();p.mouse.move(20,20)
 assert np.abs(pic('pressed')-pic('hover'))[880:1000,715:840].mean()>3
 p.wait_for_timeout(210);assert playing() and 54<val()<56
 edge="() => document.querySelector('.cue[aria-current] .lyric-line:last-child').style.getPropertyValue('--edge')"
 v=p.evaluate(edge);p.wait_for_timeout(250);assert p.evaluate(edge)!=v
 p.wait_for_function("document.querySelector('.cue[aria-current]').dataset.index==='4'",timeout=5000)
 shot('following',delay=600);click('#play')
 t=val();p.wait_for_timeout(400);assert val()==t and not playing() and selected('cue')==4 and scroll('#lyrics')>720
 assert visibleLabel('#elapsed')=='0:'+str(int(t)) or t>=60
 ok('Hover, press, playback progression, karaoke, follow, pause',t)
 click('#play');click('#mic');t=val()
 assert playing() and p.locator('#lyrics').is_hidden()
 shot('hidden');click('#mic');assert p.locator('#lyrics').is_visible() and val()>t and playing()
 click('#play');assert not playing()
 ok('Resume and live lyrics toggle')
 a=bounds('#seek');x,y,w=a['x'],a['y']+a['height']/2,a['width']
 for f in [0.01,.35311,.48,.95]:
  p.mouse.click(x+f*w,y);p.wait_for_timeout(120)
  expected=(54*f/.35311 if f<=.35311 else 54+(f-.35311)*112/.64689)
  assert abs(val()-expected)<.6 and not playing(),(f,expected,val())
 p.mouse.move(x+.2*w,y);p.mouse.down()
 for dx,dy in [(w+100,60),(-100,-120),(.8*w,35)]:
  p.mouse.move(x+dx,y+dy,steps=4);p.wait_for_timeout(70)
  if dx>w:assert val()==166
  if dx<0:assert val()==0
 p.mouse.up();p.mouse.move(x,y);p.wait_for_timeout(150);assert 129<val()<134
 shot('scrub')
 for key,target in [('Home',0),('ArrowRight',5),('ArrowUp',10),('ArrowLeft',5),('ArrowDown',0),('End',166),('PageDown',151)]:
  press(key);assert val()==target,(key,target,val())
 ok('Mapped seek, captured drag outside both endpoints, release, keyboard seek')
 press('Home');press('Space');assert playing()
 p.mouse.click(x+.52*w,y);p.wait_for_timeout(100);assert playing() and 82<val()<88
 click('#play');click('#next');i=selected();assert playing() and i!=11
 click('#previous');assert selected()==11
 click('#next');assert selected()==i
 visited={11,i}
 for j in range(11):
  click('#next');k=selected();assert k not in visited;visited.add(k)
 assert len(visited)==13
 ok('Shuffle cycle, history and forward queue',sorted(visited))
 click('#shuffle');assert p.get_attribute('#shuffle','aria-pressed')=='false'
 p.locator('.track[data-index="12"]').click();p.wait_for_timeout(150)
 assert selected()==12 and visibleLabel('#duration')=='3:18'
 click('#next');assert selected()==0
 click('#previous');assert selected()==12
 click('#repeat');assert p.get_attribute('#repeat','aria-pressed')=='true'
 shot('repeat')
 p.mouse.click(x+w-.2,y);p.wait_for_timeout(610)
 assert playing() and selected()==12 and val()<3,(selected(),val())
 click('#repeat');p.mouse.click(x+w-.2,y);p.wait_for_timeout(610)
 assert playing() and selected()==0 and val()<3,(selected(),val())
 ok('Sequential wrap, repeat and automatic advancement')
 reset()
 click('#previous');assert selected()!=11 and playing()
 click('#next');assert selected()==11
 click('#play');press('ArrowRight'); assert 5<=val()<=7
 press('ArrowLeft');assert val()<=2
 ok('Previous from initial shuffled track, forward history, transport key seeking')
 reset()
 top=scroll('#tracks');scrollMouse(935,615,-525);assert scroll('#tracks')<top
 shot('tracks-scroll')
 p.mouse.click(915,594);p.wait_for_timeout(100)
 idx=selected();assert idx!=11 and playing() and val()<2
 assert visibleLabel('#title')==p.locator('.track[aria-current] .track-name').inner_text()
 assert visibleLabel('#duration')==p.locator('.track[aria-current] .track-length').text_content()
 shot('selected')
 p.mouse.click(901,690);p.wait_for_timeout(190);assert selected()!=idx
 click('#play');assert not playing()
 ok('Wheel scroll, multiple track selections and metadata')
 reset()
 top=scroll('#lyrics');scrollMouse(1400,633,350)
 assert scroll('#lyrics')>top
 shot('lyrics-scroll')
 assert p.locator('.cue-tail').evaluate("e=>getComputedStyle(e).opacity==='0'")
 p.wait_for_timeout(3370)
 assert abs(scroll('#lyrics')-top)<3,(top,scroll('#lyrics'))
 assert p.locator('.cue-tail').evaluate("e=>getComputedStyle(e).opacity==='1'")
 p.mouse.click(1370,464);p.wait_for_timeout(600)
 assert abs(val()-30)<.01 and selected('cue')==2 and not playing(),(val(),selected('cue'))
 shot('lyric-click')
 click('#play');p.locator('.cue[data-index="3"]').click();p.wait_for_timeout(300)
 assert selected('cue')==3 and playing() and 45<=val()<47
 ok('Lyrics manual scrolling, idle follow, click seek while paused and playing')
 reset()
 press('Tab')
 assert p.evaluate('document.activeElement.matches(":focus-visible")')
 shot('focus')
 press('ArrowDown');press('Enter');assert playing()
 for i in range(30):
  if p.evaluate("document.activeElement.id==='play'"):break
  press('Tab')
 assert p.evaluate("document.activeElement.id==='play'");press('Space');assert not playing()
 shot('focus-play');press('Enter');assert playing();press('Space')
 press('b');assert p.locator('dialog').is_visible()
 shot('menu');press('ArrowDown');press('Escape')
 assert p.evaluate("document.activeElement.id==='play'") and not playing()
 ok('Tab, visible focus, Enter, Space, B menu navigation and focus restoration')
 reset()
 press('b');press('ArrowDown');press('Enter');shot('white',delay=220)
 assert pic('white')[5,5].min()==255
 press('b');click('[data-bg="black"]');p.mouse.move(5,5);shot('black',delay=220)
 assert pic('black')[5,5].max()==0
 for shotname,target in [('black',0),('white',1)]:
  patch=pic(shotname)[355:481,696:1002]
  assert patch.max()<25 if not target else patch.min()>135
  assert patch.std((0,1)).max()<2.5  # spatial uniformity within each color channel
 press('b');click('[data-bg="color"]');shot('spectrum')
 press('b');click('[data-bg="original"]');shot('restored',delay=220)
 assert val()==54 and not playing()
 ok('Menu backgrounds, white and black transmission, restore')
 for file in ['colorful.png','moving.webm']:
  press('b')
  with p.expect_file_chooser() as fc:p.locator('#choose').click()
  fc.value.set_files(str(media/file))
  p.mouse.move(3,3)
  shot('file-'+file.split('.')[0],delay=400)
  assert p.locator('#notice').is_hidden() and not p.locator('dialog').is_visible()
  buf=base64.b64encode((media/file).read_bytes()).decode()
  mime='video/webm' if file.endswith('webm') else 'image/png'
  transfer=p.evaluate_handle("""([s,m,name])=>{const d=new DataTransfer(),b=Uint8Array.from(atob(s),c=>c.charCodeAt(0));d.items.add(new File([b],name,{type:m}));return d}""",[buf,mime,file])
  p.dispatch_event('body','dragover',{'dataTransfer':transfer});p.dispatch_event('body','drop',{'dataTransfer':transfer});transfer.dispose()
  shot('drop-'+file.split('.')[0],delay=420)
  assert p.locator('#notice').is_hidden()
  if mime=='image/png': assert np.array_equal(pic('file-colorful'),pic('drop-colorful'))
  p.evaluate("""async ([url,type])=>{const el=window.demo=document.createElement(type);el.loop=true;el.muted=true;el.src=url;if(type==='video')await el.play(); await window.setAeroBackground(el)}""",['data:'+mime+';base64,'+buf,'video' if mime=='video/webm' else 'img'])
  if mime=='video/webm':
   shot('video-1',delay=120);shot('video-2',delay=490)
   assert np.abs(pic('video-1')-pic('video-2'))[347:475,721:998].mean()>3
  else:
   shot('image');assert np.array_equal(pic('image'),pic('drop-colorful'))
 ok('File chooser, drop and element API for images and video')
 p.evaluate("""async()=>{const el=window.movie=document.createElement('canvas');el.width=400;el.height=260; const g=el.getContext('2d');g.fillStyle='red';g.fillRect(0,0,400,260); await window.setAeroBackground(el)}""")
 shot('canvas-1')
 p.evaluate("""()=>{movie.width=810;const g=movie.getContext('2d');g.fillStyle='lime';g.fillRect(0,0,810,260)}""")
 shot('canvas-2',delay=250)
 assert np.abs(pic('canvas-1')-pic('canvas-2'))[347:475,721:998].mean()>80
 failed=p.evaluate("""async()=>{try{let bad=document.createElement('canvas');bad.width=0;await window.setAeroBackground(bad)}catch{return true}}""")
 assert failed and val()==54
 shot('canvas-recovery');assert np.array_equal(pic('canvas-2'),pic('canvas-recovery'))
 # An asynchronously decoded, superseded element may no longer take over.
 swapped=p.evaluate("""async()=>{
   const old=new Image(), resume=old.decode.bind(old);
   let ready;const gate=new Promise(r=>ready=r);old.decode=()=>gate.then(resume);
   const losing=window.setAeroBackground(old); const next=window.setAeroBackground(movie);
   ready();await Promise.all([losing,next]); return true;
 }""")
 assert swapped
 p.set_input_files('#file',{'name':'corrupt.png','mimeType':'image/png','buffer':b'not a media file'})
 expect(p.locator('#notice')).to_be_visible()
 shot('load-error');assert np.array_equal(pic('load-error')[:890],pic('canvas-2')[:890])
 p.evaluate("demo.pause()")
 ok('Stale decode ignored and invalid file reported without losing background')
 press('b');click('[data-bg="original"]');p.mouse.move(3,3)
 expect(p.locator('#notice')).to_be_hidden(timeout=4600)
 shot('original-again',delay=180)
 a=np.array(Image.open(out/'untouched.png').resize((1920,1080)))
 assert np.abs(pic('original-again')[:360,:220]-a[:360,:220]).mean()<3
 ok('Live canvas resizing, failed replacement preserves current source, paused media sync')
 for w,h,d in [(1280,720,1),(390,844,2)]:
  a=pageFor(browser,w,h,d);label='portrait' if h>w else 'landscape'
  capture(a,label)
  for ww,hh in [(w,h),(h,w),(w,h)]:
   a.set_viewport_size(dict(width=ww,height=hh));a.wait_for_timeout(200)
   s=min(ww/3840,hh/2160);ox=(ww-3840*s)/2;oy=(hh-2160*s)/2
   assert a.evaluate('[optics.width,optics.height]')==[ww*d,hh*d]
   for px,py,name in [(1172,1881,'shuffle'),(1344,1881,'previous'),(1558,1881,'play'),(1765,1881,'next'),(1945,1881,'repeat'),(2342,376,'mic'),(1442,1881,'play'),(1428,1881,'previous'),(1688,1881,'next'),(1558,1700,'seek')]:
    pos=(ox+px*s,oy+py*s)
    hit=a.evaluate('([x,y])=>document.elementFromPoint(x,y)?.id',pos)
    assert hit==name,(ww,hh,pos,name,hit)
   a.mouse.click(ox+1558*s,oy+1881*s);a.wait_for_timeout(130)
   assert playing(a)
   click('#play',a);assert not playing(a)
   a.mouse.click(ox+1558*s,oy+1700*s);a.wait_for_timeout(130);assert 76<val(a)<83
  start_scroll=scroll('#tracks',a)
  scrollMouse(ox+1430*s,oy+1050*s,-350,a)
  assert scroll('#tracks',a)<start_scroll
  scrollMouse(ox+2600*s,oy+1250*s,190,a);assert scroll('#lyrics',a)>625
  capture(a,label+'-interaction')
  a.context.close()
  ok('Viewport resize and overlap hits, seeking, scrolling',w,h,d)
