"""Exercise the exported application offline using real Chrome input.

Run from the project root while the GPU is claimed:
    python3 tests/interact.py out/<iteration>
For faster passes use --quick (DPR 1 base session and fewer preview images).
Use --only playback,actions to re-run individual checks.
"""
from pathlib import Path
import argparse
import base64
import json
import re
import time
import traceback
import zipfile

import cv2
import numpy as np
from playwright.sync_api import sync_playwright, expect
from common import launch

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
URL = (ROOT / "dist" / "index.html").as_uri()
WIDTH, HEIGHT = 2368, 1750
cv2.setNumThreads(2)
expect.set_options(timeout=2500)

def data(name):
    return base64.b64encode((FIX / name).read_bytes()).decode()

def crop(image, rect):
    h, w = image.shape[:2]
    s = min(w / WIDTH, h / HEIGHT)
    dx, dy = (w - WIDTH * s) / 2, (h - HEIGHT * s) / 2
    l,t,r,b = rect
    return image[round(dy+s*t):round(dy+s*b), round(dx+s*l):round(dx+s*r)]

def diff(a,b,rect):
    return round(float(cv2.absdiff(crop(a, rect), crop(b, rect)).mean()), 2)

def check(ok, msg):
    if not ok:
        raise AssertionError(msg)

def clock(text):
    m,s = map(int,text.strip().split(':'))
    return m*60+s

# Patches are specified in 2368 x 1750 coordinates. Avoid controls in
# motion and actual artwork when testing optical transmission.
PATCHES = dict(
    margin=(281,68,450,111), search=(1202,68,1443,104),
    sidebar=(182,268,369,294), home=(260,210,430,240),
    playlist=(385,735,459,818), main=(1240,663,1488,799),
    table=(1030,1084,1250,1146), selected=(1050,961,1295,1027),
    player=(558,1598,743,1659), playerRight=(1560,1604,1771,1663),
)

class Suite:
    def __init__(self, browser, opts):
        self.browser = browser
        self.opts = opts
        self.dir = opts.output
        self.dir.mkdir(parents=True, exist_ok=True)
        self.ctx = None
        self.p = None
        self.r = dict(tests={}, metrics={}, console=[], issues=[], network=[], requests=[], shots=[])
        self.label = ''
        self.start = time.monotonic()

    def problem(self, message):
        self.r['issues'].append(dict(scenario=self.label, message=str(message)))

    def console(self, msg):
        if msg.type not in ['warning','error']:
            return
        self.r['console'].append(dict(scenario=self.label, type=msg.type, message=msg.text[:850]))
        if msg.type == 'error' or re.search(r'INVALID_|GL_ERROR|shader failed|compile error|texture.*incomplete|context lost',msg.text,re.I):
            self.problem(msg.text[:850])

    def fresh(self, width=1184, height=875, dpr=None):
        if self.ctx:
            self.ctx.close()
        ratio = dpr if dpr is not None else (1 if self.opts.quick else 2)
        self.ctx=self.browser.new_context(
            viewport=dict(width=width, height=height), device_scale_factor=ratio,
            offline=True, accept_downloads=True, service_workers='block')
        p=self.p=self.ctx.new_page()
        p.set_default_timeout(2700)
        p.on('console', self.console)
        p.on('pageerror', lambda error: self.problem(str(error)))
        p.on('requestfailed', lambda r: self.problem(f'{r.failure} {r.url[:150]}'))
        def request(req):
            if req.url.startswith(('http:', 'https:','ws:','wss:')):
                self.problem(f'External {req.url[:150]}')
                self.r['network'].append(req.url[:150])
            elif req.url.startswith('file:') and req.url not in self.r['requests']:
                self.r['requests'].append(req.url)
        p.on('request',request)
        p.goto(URL, wait_until='load', timeout=20000)
        p.wait_for_selector('body.ready',state='attached',timeout=15000)
        p.evaluate("async()=>{await document.fonts.ready}")
        self.frames()

    def frames(self, count=2):
        self.p.evaluate('''n=>new Promise(resolve=>{
            function frame(){ if(--n<=0) resolve(true); else requestAnimationFrame(frame) }
            requestAnimationFrame(frame)
        })''', count)

    def shot(self, name, measure=False, device=False):
        if self.opts.quick and not measure and not name.startswith('FAIL'):
            return
        path=self.dir/(name+('.png' if device else '.jpg'))
        raw=self.p.screenshot(path=str(path),caret='initial',scale='device' if device else 'css',
                              **({} if device else dict(type='jpeg',quality=94)))
        self.r['shots'].append(path.name)
        if measure:
            return cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)

    def find(self, selector):
        return self.p.locator(selector).first

    def click(self, selector):
        self.find(selector).click()

    def named(self, root, label):
        return self.p.locator(root).get_by_text(re.compile(label, re.I)).first

    def key(self, key):
        self.p.keyboard.press(key)

    def text(self, selector):
        return self.find(selector).inner_text().strip()

    def visible(self, selector):
        expect(self.find(selector)).to_be_visible()

    def hidden(self, selector):
        expect(self.find(selector)).to_be_hidden()

    def active(self, selector, cls):
        return self.find(selector).evaluate('(e,c)=>e.classList.contains(c)',cls)

    def checked(self, selector, cls, expected=True):
        check(self.active(selector,cls)==expected, f'{selector} expected {cls}={expected}')

    def drag(self, selector, u, v, y=.5):
        b=self.find(selector).bounding_box()
        check(b, 'Missing target '+selector)
        p=self.p.mouse
        p.move(b['x']+u*b['width'], b['y']+b['height']*y)
        p.down()
        p.move(b['x']+v*b['width'], b['y']+b['height']*y, steps=6)
        p.up()

    def fraction(self, selector):
        return self.find(selector).evaluate('e=>(+e.value-Number(e.min||0))/(Number(e.max||100)-Number(e.min||0))')

    def gl(self):
        info=self.p.evaluate('''()=>{
            const gl=[...document.querySelectorAll("canvas")].map(c=>c.getContext("webgl2")).find(Boolean)
            if(!gl) return null;
            const ext=gl.getExtension("WEBGL_debug_renderer_info")
            return {renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
                width:gl.drawingBufferWidth,height:gl.drawingBufferHeight,lost:gl.isContextLost(),err:gl.getError(),
                dpr:devicePixelRatio,css:[innerWidth,innerHeight]}
        }''')
        check(info and not info['lost'] and not info['err'],f'Invalid WebGL state: {info}')
        self.r['metrics'].setdefault("buffers",[]).append(info)
        for axis,key in enumerate(('width','height')):
            check(abs(info[key]-round(info['css'][axis]*info['dpr']))<=1,f'Buffer mismatch: {info}')

    def initial(self):
        p=self.p
        self.gl()
        check(self.text('#elapsed')=='0:42' and self.text('#duration')=='3:56','Initial clock')
        check(self.text('#nowSong')=='We Ride','Wrong initial song')
        self.checked('body','playing',False)
        self.visible('#albumView')
        self.hidden('#other')
        self.hidden('#bgMenu')
        self.visible('.track.current .rowSave.saved')
        check(p.locator('.track').count()==12,'Missing tracks')
        names = p.locator('.trackTitle').all_text_contents()
        check(names[:5]==['We Ride','Dem Haters','Final Goodbye','Break It Off','Crazy Little Thing Called Love'],str(names))
        durations = p.locator('.track .time').all_text_contents()
        check(sum(clock(t) for t in durations)==2747,str(durations))
        check(p.locator('.list').count()>=8,'Not enough playlists')
        check(p.evaluate("!document.querySelector(':focus')"),'Focus at load')
        check(p.evaluate('[...document.images].filter(i=>i.complete&&!i.naturalWidth).length')==0,'Broken image')
        check(self.find('#search').input_value()=='','Search prefilled')
        self.r['metrics']['initialTracks']=names
        p.wait_for_timeout(1060)
        check(self.text('#elapsed')=='0:42','Clock running on load')
        self.accessibility()

    def accessibility(self):
        cdp=self.ctx.new_cdp_session(self.p)
        ax=cdp.send('Accessibility.getFullAXTree')['nodes']
        widgets = [node for node in ax if not node['ignored'] and node.get('role',{}).get('value') in
                   ['button','link','slider','searchbox','textbox','menuitem','menuitemcheckbox','menuitemradio','scrollbar']]
        names=[n.get('name',{}).get('value') for n in widgets]
        self.r['metrics'].setdefault('accessibility',{})[self.label]=dict(widgets=len(names),unnamed=names.count('')+names.count(None))
        check(all(names),f'Unnamed controls {[n["backendDOMNodeId"] for n,a in zip(widgets,names) if not a]}')
        cdp.detach()

    def firstPress(self, selector):
        check(self.text('#elapsed')=='0:42', 'Unexpected start timestamp')
        self.click(selector)
        self.checked('body','playing')
        self.p.wait_for_function("document.querySelector('#elapsed').textContent!=='0:42'",timeout=2400)
        t=clock(self.text('#elapsed'))
        check(43<=t<47,f'First press starts at {t}')
        check(abs(self.fraction('#seek')-t/236)<.015, 'Progress is out of sync')
        self.shot('playing-'+selector[1:])
        self.click('#play' if selector=='#albumPlay' else '#albumPlay')
        self.checked('body','playing',False)
        before=self.text('#elapsed')
        if not self.opts.quick:
            self.p.wait_for_timeout(1080)
            check(self.text('#elapsed')==before,'Clock still moving on pause')

    def playback(self):
        self.firstPress('#albumPlay')
        self.fresh()
        self.firstPress('#play')

    def sliders(self):
        self.drag('#seek',self.fraction('#seek'),.61)
        check(abs(clock(self.text('#elapsed'))-144)<6,self.text('#elapsed'))
        self.drag('#volume',self.fraction('#volume'),.23)
        v=self.fraction('#volume')
        check(abs(v-.23)<.06,'Volume drag')
        self.click('#mute')
        check(self.fraction('#volume')==0,'Mute slider')
        self.shot('muted')
        self.click('#mute')
        check(abs(self.fraction('#volume')-v)<.01,'Mute restoration')
        self.find('#volume').press('ArrowRight')
        check(self.fraction('#volume')>v,'Volume keyboard step')
        self.find('#seek').press('Home')
        check(clock(self.text('#elapsed'))<=1,'Seek keyboard Home')
        self.find('#seek').press('ArrowRight')
        check(self.fraction('#seek')>0,'Seek keyboard step')

    def transport(self):
        self.click('.track[data-index="1"] .rowPlay')
        check(self.text('#nowSong')=='Dem Haters','Row selection')
        self.checked('body','playing')
        self.visible('.track.current[data-index="1"]')
        self.click('#next')
        check(self.text('#nowSong')=='Final Goodbye','Next')
        self.click('#prev')
        check(self.text('#nowSong')=='Dem Haters','Previous')
        self.click('#shuffle')
        self.checked('#shuffle','active')
        order=[self.text('#nowSong')]
        for _ in range(5):
            self.click('#next')
            order.append(self.text('#nowSong'))
        check(len(set(order))==len(order),f'Shuffle duplicates {order}')
        self.r['metrics']['shuffle']=order
        self.click('#shuffle')
        self.checked('#shuffle','active',False)
        self.click('#repeat')
        expect(self.find('#repeat')).to_have_attribute('aria-label',re.compile('all',re.I))
        if not self.active('.track[data-index="11"]','current'):
            self.click('.track[data-index="11"] .rowPlay')
        check(self.text('#duration')=='2:52','Last song duration')
        self.shot('last-track')
        self.drag('#seek',.65,.998)
        expect(self.find('#nowSong')).to_have_text('We Ride',timeout=3400)
        self.checked('body','playing')
        self.click('#repeat')
        expect(self.find('#repeat')).to_have_attribute('aria-label',re.compile('one',re.I))
        self.drag('#seek',.45,.997)
        self.p.wait_for_function("Number(document.querySelector('#seek').value)<5",timeout=3400)
        check(self.text('#nowSong')=='We Ride','Repeat one advanced song')
        self.checked('body','playing')
        self.click('#repeat')
        self.checked('#repeat','active',False)
        self.drag('#seek',.4,.998)
        expect(self.find('#nowSong')).to_have_text('Dem Haters',timeout=3400)
        self.click('.track[data-index="11"] .rowPlay')
        self.drag('#seek',.4,.998)
        self.p.wait_for_function("!document.body.classList.contains('playing')",timeout=3400)
        check(self.text('#nowSong')!= 'We Ride','Unexpected wrap with repeat off')

    def search(self):
        self.click('#search')
        self.p.keyboard.type('Break It Off',delay=13)
        check(self.find('#search').input_value()=='Break It Off','Editable search stole B key')
        self.hidden('#bgMenu')
        check(self.p.evaluate('''()=>{const s=document.querySelector('#search');
            return document.activeElement===s && s.selectionStart===s.value.length &&
              !['transparent','rgba(0, 0, 0, 0)'].includes(getComputedStyle(s).caretColor)}'''),'Missing caret')
        self.shot('search-caret')
        self.key('Enter')
        self.visible('#other .resultRow')
        self.visible('#other [data-track="3"]')
        self.shot('search-results')
        self.click('#search')
        self.key('Escape')
        check(self.find('#search').input_value()=='','Escape did not clear')
        self.key('Control+a')
        self.p.keyboard.type('zzzzNoMatch')
        self.key('Enter')
        self.hidden('#other .resultRow')
        self.click('#search')
        self.key('Control+a')
        self.p.keyboard.type('Final Goodbye')
        self.key('Enter')
        self.click('#other [data-track="2"] .rowPlay')
        check(self.text('#nowSong')=='Final Goodbye','Search selection')
        self.click('#home')
        self.visible('#albumView')
        self.click('#searchNav')
        self.visible('#other')
        expect(self.find('#search')).to_be_focused()
        self.p.keyboard.type('b')
        check('b' in self.find('#search').input_value(),'Lowercase b')
        self.hidden('#bgMenu')
        self.click('#library')
        self.visible('#other')
        library=self.text('#other h1')
        self.click('#back')
        check(self.text('#other h1')!=library,'Back failed')
        self.click('#forward')
        check(self.text('#other h1')==library,'Forward failed')
        self.click('#brand')
        self.visible('#albumView')

    def keyboard(self):
        p=self.p
        self.key('Tab')
        check(p.evaluate("!!document.querySelector(':focus-visible')"),'Keyboard focus invisible')
        self.shot('keyboard-focus')
        for _ in range(25):
            if p.evaluate("document.activeElement.id==='albumPlay' || document.activeElement.id==='upgrade'"): break
            self.key('Tab')
        self.key('Enter')
        if not self.active('body','playing'):
            self.visible('[role="dialog"]')
            self.key('Escape')
            self.hidden('[role="dialog"]')
            expect(self.find('#upgrade')).to_be_focused()
        self.click('#device')
        self.visible('[role="menu"]')
        self.accessibility()
        before=p.evaluate("document.activeElement.textContent")
        self.key('ArrowDown')
        after=p.evaluate("document.activeElement.textContent")
        check(before!=after, 'Menu arrow navigation')
        self.key('Escape')
        self.hidden('[role="menu"]')
        expect(self.find('#device')).to_be_focused()
        self.key('Space')
        self.visible('[role="menu"]')
        self.key('End')
        self.key('Enter')
        self.hidden('[role="menu"]')
        self.click('#device')
        self.named('#popup','This computer').click()
        self.click('#device')
        self.named('#popup','Living room').click()
        self.click('#device')
        expect(self.named('#popup','Living room')).to_have_attribute('aria-checked','true')
        self.shot('device-menu')
        p.mouse.click(round(p.viewport_size['width']*.63),round(p.viewport_size['height']*.32))
        self.hidden('[role="menu"]')
        self.click('#device')
        self.named('#popup','Studio headphones').click()
        self.hidden('[role="menu"]')
        def style():
            return self.find('#albumPlay').evaluate("""e=>[e,...e.querySelectorAll('svg')].map(t=>{
                 const s=getComputedStyle(t)
                 return [s.opacity,s.filter,s.transform,s.rotate,s.scale,s.boxShadow,s.backgroundColor]})""")
        normal=style()
        self.find('#albumPlay').hover()
        p.wait_for_timeout(175)
        hover=style()
        self.shot('play-hover')
        p.mouse.down()
        p.wait_for_timeout(145)
        down=style()
        self.shot('play-down')
        p.mouse.up()
        check(normal!=hover and hover!=down,'Missing hover/pressed styling')
        self.r['metrics']['pointerStyles']=[normal,hover,down]

    def scrolling(self):
        p=self.p
        def offset(sel):
            return self.find(sel).evaluate('e=>e.scrollTop')
        def drag_thumb(sel,fraction):
            t=self.find(sel+' i').bounding_box()
            c=self.find(sel).bounding_box()
            check(t and c,f'Missing {sel}')
            x=t['x']+t['width']/2
            y=t['y']+t['height']/2
            to=c['y']+t['height']/2+(c['height']-t['height'])*fraction
            p.mouse.move(x,y)
            p.mouse.down()
            p.mouse.move(x,to,steps=7)
            p.mouse.up()
            self.frames(3)
        for area, thumb, other in [('#lists','#listScroll','#tracks'),('#tracks','#trackScroll','#lists')]:
            start=offset(area)
            prev=offset(other)
            self.find(area).hover()
            p.mouse.wheel(0,210)
            p.wait_for_function('([s,v])=>document.querySelector(s).scrollTop>v',arg=[area,start])
            p.wait_for_timeout(110)
            wheel=offset(area)
            drag_thumb(thumb,.92)
            bottom=offset(area)
            check(bottom>wheel,f'{thumb} down {bottom} vs wheel {wheel}')
            self.shot(thumb[1:]+'-drag')
            drag_thumb(thumb,0)
            check(offset(area)<wheel,f'{thumb} up')
            check(abs(offset(other)-prev)<2,'Scroll leaked to other area')
            self.r['metrics'][thumb]=dict(wheel=wheel,bottom=bottom,rest=offset(area))
        self.click('#collapse')
        self.hidden('#lists')
        self.hidden('#listScroll')
        self.shot('collapsed')
        self.click('#collapse')
        self.visible('#lists')
        self.visible('#listScroll')

    def window(self):
        p=self.p
        self.click('#maximize')
        self.checked('#stage','maximized')
        self.shot('window-max')
        self.click('#maximize')
        self.checked('#stage','maximized',False)
        for id in ('minimize','close'):
            self.click('#'+id)
            self.visible('#restore')
            self.shot('window-'+id)
            self.find('#restore').press('Enter')
            self.hidden('#restore')
            self.visible('#albumView')
        self.click('#full')
        p.wait_for_timeout(120)
        self.shot('fullscreen')
        fs=p.evaluate("!!document.fullscreenElement")
        self.r['metrics']['fullscreen']=fs
        check(fs or self.find('#full').get_attribute('aria-pressed')=='true','Fullscreen action missing')
        self.click('#full')
        p.wait_for_function("!document.fullscreenElement")
        # Simulate permission denial in a disposable context.
        p.evaluate("()=>{document.documentElement.requestFullscreen=()=>Promise.reject(new DOMException('Denied','NotAllowedError'))}")
        self.click('#full')
        self.checked('#stage','theater')
        self.key('Escape')
        self.checked('#stage','theater',False)

    def layout(self):
        p=self.p
        self.gl()
        dims=p.evaluate('''()=>{
            const b=document.querySelector('#stage').getBoundingClientRect()
            const unreachable=[...document.querySelectorAll('header button,nav button,#albumView>button,footer button,input[type=range]')]
              .filter(e=>{const box=e.getBoundingClientRect()
                return !e.contains(document.elementFromPoint(box.left+box.width/2,box.top+box.height/2))
              }).map(e=>e.id)
            return {x:b.x,y:b.y,w:b.width,h:b.height,W:innerWidth,H:innerHeight,unreachable}
        }''')
        self.r['metrics'].setdefault('layout',[]).append(dims)
        w,h=dims['W'],dims['H']
        s=min(w/WIDTH,h/HEIGHT)
        check(abs(dims['w']-s*WIDTH)<1 and abs(dims['h']-s*HEIGHT)<1 and
              abs(dims['x']*2+dims['w']-w)<1 and abs(dims['y']*2+dims['h']-h)<1,f'Wrong fit {dims}')
        check(not dims['unreachable'],'Overlap: '+str(dims['unreachable']))

    def responsive(self):
        self.layout()
        self.click('#play')
        self.p.set_viewport_size(dict(width=1632,height=850))
        self.frames(3)
        self.layout()
        self.shot('wide-desktop')
        self.click('#next')
        check(self.text('#nowSong')=='Dem Haters','Wide controls')
        self.p.set_viewport_size(dict(width=390,height=844))
        self.frames(3)
        self.layout()
        self.shot('portrait')
        self.click('#play')
        self.checked('body','playing',False)
        self.click('#albumMore')
        self.visible('[role="menu"]')
        self.shot('portrait-menu')
        self.key('Escape')
        self.click('#search')
        self.p.keyboard.type('We Ride')
        self.key('Enter')
        self.visible('#other [data-track="0"]')
        self.click('#home')
        self.p.set_viewport_size(dict(width=1184,height=875))
        self.frames(3)
        self.layout()
        check(self.text('#nowSong')=='Dem Haters','Resize lost playback')
        self.fresh(1512,982,1 if not self.opts.quick else 2)
        self.layout()
        self.click('#albumPlay')
        self.checked('body','playing')

    def bgmenu(self):
        if not self.find('#bgMenu').is_visible():
            self.key('b')
        self.visible('#bgMenu')

    def choose(self,name):
        self.bgmenu()
        with self.p.expect_file_chooser() as upload:
            self.click('#chooseBg')
        upload.value.set_files(FIX/name)
        self.p.wait_for_timeout(230)
        self.frames(3)

    def drop(self,name):
        self.find('body').drop({'files':[FIX/name]})
        self.p.wait_for_timeout(230)
        self.frames(3)

    def reset(self):
        self.bgmenu()
        self.click('#resetBg')
        self.hidden('#bgMenu')
        self.p.wait_for_timeout(260)
        self.frames(3)

    def transmission(self, key,a,b,low=.9):
        differences={k:diff(a,b,rect) for k,rect in PATCHES.items()}
        self.r['metrics'][key]=differences
        flat=[k for k,v in differences.items() if v<low]
        check(not flat,f'{key} missing response {flat}: {differences}')

    def restoreCheck(self,name,baseline):
        self.reset()
        # Avoid keyboard focus or the pointer on buttons in the patches
        # used for comparison. Only fixed, unlabeled interiors are sampled.
        self.p.mouse.move(2,2)
        self.p.wait_for_timeout(160)
        restored=self.shot(name,True)
        errors={k:diff(baseline,restored,rect) for k,rect in PATCHES.items()}
        self.r['metrics'][name]=errors
        check(max(errors.values())<2.8,f'Reset mismatch {errors}')

    def backgrounds(self):
        self.p.mouse.move(2,2)
        baseline=self.shot('background-original',True)
        self.bgmenu()
        self.shot('background-menu')
        self.key('Escape')
        self.hidden('#bgMenu')
        self.key('Shift+b')
        self.visible('#bgMenu')
        self.choose('black.png')
        black=self.shot('background-black',True)
        self.drop('white.png')
        white=self.shot('background-white',True)
        self.transmission('black-white',black,white,7.)
        check(crop(black,PATCHES['margin']).mean()<10 and crop(white,PATCHES['margin']).mean()>242,'Wrong black/white')
        for name,image in [('white',white),('black',black)]:
            # The original sun, water drops and grass must disappear from
            # the live wallpaper. Check localized high frequencies as well
            # as the contrast of the sun's center against the outer halo.
            stats={}
            for k,rect in [('sun',(2000,235,2240,353)),('droplet',(2180,562,2294,704)),('grass',(1800,1315,2010,1371))]:
                gray=cv2.cvtColor(crop(image,rect),cv2.COLOR_BGR2GRAY)
                stats[k]=round(float(cv2.Laplacian(gray,cv2.CV_32F).std()),2)
            self.r['metrics']['scenery-'+name]=stats
            check(max(stats.values())<8,f'Remaining scenery edges {stats}')
        self.drop('pattern.png')
        pattern=self.shot('background-pattern',True)
        self.gl()
        self.transmission('pattern-white',pattern,white)
        self.patternSampling('standard',pattern)
        for name,(w,h) in [('landscape',(1590,811)),('portrait',(390,844))]:
            self.p.set_viewport_size(dict(width=w,height=h))
            self.frames(4)
            self.patternSampling(name,self.shot('pattern-'+name,True))
        self.p.set_viewport_size(dict(width=1184,height=875))
        self.frames(3)
        self.restoreCheck('restored-file',baseline)

    def patternSampling(self,name,image):
        source=cv2.imread(str(FIX/'pattern.png'))
        h,w=image.shape[:2]
        # Sample a projected cover with scipy-free OpenCV remapping. Outside
        # the stage, compare unobstructed wallpaper. Inside, allow tint.
        scale=max(w/source.shape[1],h/source.shape[0])
        v,u=np.mgrid[:h,:w].astype('float32')
        sx=(u+.5-w/2)/scale+source.shape[1]/2-.5
        sy=(v+.5-h/2)/scale+source.shape[0]/2-.5
        expected=cv2.remap(source,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        samples=[(350,80),(1240,680),(1310,337),(1390,530),(1420,630),
                 (1560,641),(1650,537),(1760,716),(1524,870),(1880,1100),
                 (1900,870),(1890,716),(2210,645)]
        errors=[]
        for x,y in samples:
            rect=(x-14,y-14,x+14,y+14)
            a=crop(image,rect).mean((0,1))
            b=crop(expected,rect).mean((0,1))
            errors.append(round(float(abs(a-b).mean()),2))
        fit=min(w/WIDTH,h/HEIGHT)
        margin=(abs(u-w/2)>WIDTH*fit/2+3)|(abs(v-h/2)>HEIGHT*fit/2+3)
        outer=round(float(cv2.absdiff(image,expected)[margin].mean()),2) if margin.any() else 0
        self.r['metrics']['patternSampling-'+name]=dict(inside=errors,outside=outer)
        check(np.median(errors)<37 and outer<10,f'{name} offsets {errors}, margin {outer}')

    def api(self):
        p=self.p
        baseline=self.shot('api-original',True)
        check(p.evaluate("typeof window.setAeroBackground==='function'"),'Missing source API')
        p.evaluate('''async src=>{
            const img=window.probeImage=new Image(48,64)
            img.src='data:image/png;base64,'+src
            await img.decode()
            await window.setAeroBackground(img)
        }''',data('portrait.png'))
        self.frames(3)
        orange=self.shot('api-image',True)
        patch=crop(orange,PATCHES['margin']).mean((0,1))
        check(max(abs(patch-[0,165,255]))<14,'Image colors '+str(patch))
        # Leave a video pending while a newer, usable source arrives.
        # The previous image must remain visible through this interval.
        p.evaluate('''()=>{
            window.olderDone=false
            const waiting=document.createElement('video')
            Promise.resolve(window.setAeroBackground(waiting)).then(
                ()=>window.olderDone=true,()=>window.olderDone=true)
        }''')
        self.frames(2)
        pending=self.shot('api-waiting',True)
        check(diff(orange,pending,PATCHES['main'])<2,'Blanked while waiting for media')
        p.evaluate('''async()=>{
            const c=window.probeCanvas=document.createElement('canvas')
            c.width=480;c.height=250
            const ctx=c.getContext('2d')
            window.frameColor='#2432fa'
            window.draw=()=>{
                ctx.fillStyle=window.frameColor
                ctx.fillRect(0,0,c.width,c.height)
                window.tick=requestAnimationFrame(window.draw)
            }
            window.draw()
            await window.setAeroBackground(c)
        }''')
        self.frames(3)
        p.wait_for_function("window.olderDone")
        first=self.shot('api-canvas-1',True)
        p.evaluate("window.frameColor='#f5c713'")
        self.frames(3)
        second=self.shot('api-canvas-2',True)
        self.transmission('changingCanvas',first,second,5)
        p.evaluate("()=>{window.frameColor='#42f414';window.probeCanvas.width=140;window.probeCanvas.height=360}")
        self.frames(3)
        last=self.shot('api-canvas-resized',True)
        self.transmission('canvasResize',second,last,2)
        p.evaluate("cancelAnimationFrame(window.tick)")
        # An existing paused, not-yet-decoded video is accepted. Playback
        # belongs to the API caller and must survive later replacement.
        p.evaluate('''async src=>{
            const v=window.probeVideo=document.createElement('video')
            v.src='data:video/webm;base64,'+src
            v.muted=true;v.playsInline=true;v.loop=true
            const ready=window.setAeroBackground(v)
            await v.play()
            await ready
        }''',data('live.webm'))
        self.frames(3)
        self.moving('api-video')
        def seekVideo(t):
            p.evaluate('''t=>new Promise(resolve=>{
                const v=window.probeVideo
                v.pause()
                v.addEventListener("seeked",()=>resolve(true),{once:true})
                v.currentTime=t
            })''',t)
            self.frames(4)
            return self.shot('paused-seek-'+str(t),True)
        one=seekVideo(.20)
        two=seekVideo(.58)
        self.transmission('pausedVideoSeek',one,two)
        p.evaluate('()=>probeVideo.play()')
        self.gl()
        self.restoreCheck('restored-api',baseline)
        check(p.evaluate('!probeVideo.paused && probeImage.naturalWidth===512 && probeCanvas.height===360'),'Caller source modified on release')
        p.evaluate("probeVideo.pause()")

    def moving(self,name):
        a=self.shot(name+'-1',True)
        self.p.wait_for_timeout(305)
        b=self.shot(name+'-2',True)
        self.p.wait_for_timeout(225)
        c=self.shot(name+'-3',True)
        diffs={k:max(diff(a,b,rect),diff(a,c,rect),diff(b,c,rect)) for k,rect in PATCHES.items()}
        self.r['metrics'][name]=diffs
        check(min(diffs.values())>.9,f'Frozen video {diffs}')

    def video(self):
        p=self.p
        # Record app-owned file URLs without changing browser decoding.
        p.evaluate('''()=>{
            const create=URL.createObjectURL.bind(URL)
            const revoke=URL.revokeObjectURL.bind(URL)
            window.fileURLs=new Set()
            window.fileURLCount=0
            URL.createObjectURL=source=>{
                const result=create(source)
                if (source instanceof File) { fileURLs.add(result);fileURLCount++ }
                return result
            }
            URL.revokeObjectURL=url=>{fileURLs.delete(url);revoke(url)}
        }''')
        self.choose('live.webm')
        self.moving('selected-video')
        self.drop('pattern.png')
        before=self.shot('after-video-pattern',True)
        self.drop('invalid.png')
        self.visible('#bgError')
        after=self.shot('bad-media',True)
        check(diff(before,after,PATCHES['main'])<3, 'Invalid file erased previous source')
        self.drop('live.webm')
        self.moving('dropped-video')
        self.reset()
        self.gl()
        urls=p.evaluate('({created:fileURLCount,remaining:fileURLs.size})')
        self.r['metrics']['fileURLs']=urls
        check(urls['remaining']==0,'Leaked selected/dropped files '+str(urls))

    def download(self, sel):
        with self.p.expect_download(timeout=4000) as dl:
            self.click(sel)
        result=dl.value
        check(result.failure() is None,str(result.failure()))
        with zipfile.ZipFile(result.path()) as z:
            names=z.namelist()
            artwork=next(name for name in names if name.endswith('.png'))
            text=next(name for name in names if name.endswith('.txt'))
            check(z.read(artwork)==(ROOT/'assets/images/album-cover.png').read_bytes(),'Artwork in ZIP differs')
            tracklist=z.read(text).decode()
            check(all(t in tracklist for t in self.p.locator('#tracks .trackTitle').all_text_contents()),'Track list missing songs')
            self.r['metrics']['download']=[result.suggested_filename,*names]

    def album(self):
        self.click('#albumSave')
        self.checked('#albumSave','active')
        self.click('#library')
        self.visible('#other [data-open="album"]')
        self.shot('library')
        self.click('#other [data-open="album"]')
        self.visible('#albumView')
        self.click('#albumSave')
        self.checked('#albumSave','active',False)
        self.click('#library')
        self.hidden('#other [data-open="album"]')
        self.click('#home')
        self.click('#save')
        self.checked('#tracks [data-track="0"] .rowSave','saved',False)
        self.find('#tracks .track').hover()
        self.click('#tracks [data-track="0"] .rowSave')
        self.checked('#save','saved')
        self.find('#tracks [data-track="1"]').hover()
        self.click('#tracks [data-track="1"] .rowSave')
        self.visible('#tracks [data-track="1"] .rowSave.saved')
        check('1,339' in self.text('#lists .listMeta'),'Liked count not updated')
        check(self.text('#nowSong')=='We Ride','Save started playback')
        self.checked('body','playing',False)
        self.download('#download')
        self.click('#albumMore')
        self.shot('album-menu')
        self.visible('#popup')
        self.download('#popup button:has-text("Download album")')
        self.click('#albumMore')
        self.named('#popup','Go to artist').click()
        check(self.text('#other h1')=='Rihanna','Album menu artist')
        self.click('#back')
        self.visible('#albumView')
        self.click('#albumMore')
        self.named('#popup','Add to playlist').click()
        self.named('#popup','Chill Vibes').click()
        self.click('.list[data-list="2"]')
        check(self.p.locator('#other .resultRow[data-track="0"]').count()==1,'Album playlist action')

    def actions(self):
        for selector in ['#artist','#nowArtist','#tracks .rowArtist']:
            self.click(selector)
            self.visible('#other h1')
            check(self.text('#other h1')=='Rihanna',selector)
            self.click('#other [data-open="album"]')
            self.visible('#albumView')
        self.click('#nowSong')
        check(self.text('#other h1')=='We Ride','Song details')
        self.click('#other [data-open="artist:Rihanna"]')
        self.shot('artist-view')
        self.click('#other [data-action="play-all"]')
        self.checked('body','playing')
        self.click('#play')
        self.click('#home')
        row='#tracks [data-track="2"] .rowMore'
        self.click(row)
        self.shot('row-menu')
        self.named('#popup','Go to artist').click()
        check(self.text('#other h1')=='Rihanna','Row menu artist')
        self.click('#back')
        self.click(row)
        self.named('#popup','Go to album').click()
        self.visible('#albumView')
        self.click(row)
        self.named('#popup','Play next').click()
        check(self.text('#nowSong')=='We Ride','Menu caused playback')
        self.click('#next')
        check(self.text('#nowSong')=='Final Goodbye','Queue action')
        self.click('#play')
        self.click(row)
        self.named('#popup','Add to playlist').click()
        self.named('#popup','Workout').click()
        self.click('#lists [data-list="3"]')
        self.visible('#other [data-track="2"]')
        self.click('#other .resultRow[data-index="3"] .rowMore')
        self.named('#popup','View song').click()
        self.visible('#other .resultRow')
        self.click('#other [data-action="play-all"]')
        check(self.text('#nowSong')==self.text('#other h1'),'Secondary track playback')
        self.click('#nowArtist')
        check(self.text('#nowArtist')==self.text('#other h1'),'Secondary artist view')

    def playlists(self):
        for n in range(7):
            sel=f'#lists .list[data-list="{n}"]'
            title=self.text(sel+' .listTitle')
            self.click(sel)
            check(title==self.text('#other h1'),title)
            self.checked(sel,'active')
            self.visible('#other .resultRow')
            if n==0:
                self.click('#loadMore')
                check(self.p.locator('#other .resultRow').count()>40,'Pagination')
            if n==1:
                self.shot('playlist-view')
                self.click('#other [data-action="play-all"]')
                check(self.text('#nowSong')==self.text('#other .trackTitle'),'Playlist queue')
                self.click('#next')
                check(self.text('#nowSong')==self.text('#other [data-index="1"] .trackTitle'),'Playlist queue next')
                self.click('#play')
        before=self.p.locator('#lists .list').count()
        self.click('#create')
        self.visible('#playlistName')
        self.find('#playlistName').press('Control+a')
        self.p.keyboard.type('Blues club',delay=12)
        self.hidden('#bgMenu')
        self.shot('playlist-dialog')
        self.key('Enter')
        check(self.text('#other h1')=='Blues club','Playlist creation')
        check(self.p.locator('#lists .list').count()==before+1,'Missing sidebar playlist')
        self.click('#other [data-action="rename"]')
        self.find('#popup input').fill('Jazz club')
        self.key('Enter')
        check(self.text('#other h1')=='Jazz club','Rename playlist')
        self.click('#other [data-open="album"]')
        self.click('#add')
        self.named('#popup','Jazz club').click()
        self.named('#lists','Jazz club').click()
        check(self.text('#other .trackTitle')==self.text('#nowSong'),'Player playlist add')
        self.click('#add')
        self.named('#popup','New playlist').click()
        self.find('#playlistName').fill('Concerts')
        self.key('Enter')
        self.named('#lists','Concerts').click()
        check(self.text('#other .trackTitle')==self.text('#nowSong'),'Player create and add')
        self.click('#library')
        self.click('#other [data-action="new"]')
        self.visible('#playlistName')
        self.key('Escape')
        self.hidden('#popup')
        self.click('#other [data-open="list:1"]')
        check(self.text('#other h1')=='Discover Weekly','Library cards')

    def account(self):
        for cover in ['#cover','#nowCover']:
            self.click(cover)
            self.visible('#popup.lightbox img')
            self.shot(cover[1:]+'-art')
            self.click('#popup [data-cancel]')
            self.hidden('#popup')
        self.click('#upgrade')
        self.visible('#popup')
        self.shot('premium-dialog')
        self.named('#popup','Try Premium').click()
        check('Premium' in self.text('#upgrade'),'Premium preview')
        self.click('#profile')
        self.named('#popup','^Profile$').click()
        check('Premium' in self.text('#other'),'Profile preview')
        self.click('#other [data-action="edit"]')
        self.find('#displayName').fill('Bubbles')
        self.click('#popup [type="submit"]')
        check(self.text('#other h1')=='Bubbles','Profile rename')
        self.shot('profile-view')
        self.click('#profile')
        self.named('#popup','Edit profile').click()
        self.find('#displayName').fill('oceanic')
        self.key('Enter')
        check(self.text('#profile')=='oceanic','Profile restore')
        self.click('#profile')
        self.named('#popup','Your Library').click()
        check(self.text('#other h1')=='Your Library','Profile menu')
        self.click('#upgrade')
        self.named('#popup','End preview').click()
        check(self.text('#upgrade')=='Upgrade','End premium')
        self.click('#bell')
        self.shot('notifications')
        self.named('#popup','Mark all read').click()
        self.click('#bell')
        self.named('#popup','Mark all unread').click()
        for title in ['Discover Weekly','Chill Vibes']:
            self.click('#bell')
            self.named('#popup',title).click()
            check(self.text('#other h1')==title,'Notification link')

    def queue(self):
        self.click('#tracks [data-track="0"] .rowMore')
        self.named('#popup','Play next').click()
        self.click('#next')
        check(self.text('#nowSong')=='We Ride','Immediate replay')
        self.click('#next')
        check(self.text('#nowSong')=='Dem Haters','Current-track replay must only occur once')
        self.click('#lists [data-list="3"]')
        row='#other [data-index="0"]'
        removed=self.text(row+' .trackTitle')
        self.click(row+' .rowMore')
        self.named('#popup','Remove from playlist').click()
        check(self.text(row+' .trackTitle')!=removed,'Playlist removal')

    def write(self):
        self.r['elapsedSeconds']=round(time.monotonic()-self.start,2)
        self.r['ok']=all(v['ok'] for v in self.r['tests'].values()) and not self.r['issues']
        (self.dir/'interaction.json').write_text(json.dumps(self.r,indent=2,ensure_ascii=False)+'\n')

    def run(self, scenarios):
        for name in scenarios:
            self.label=name
            t=time.monotonic()
            issueStart=len(self.r['issues'])
            outcome=self.r['tests'][name]={}
            try:
                self.fresh()
                getattr(self,name)()
                self.gl()
                check(len(self.r['issues'])==issueStart,str(self.r['issues'][issueStart:]))
                outcome['ok']=True
            except Exception as ex:
                outcome.update(ok=False,error=str(ex),trace=traceback.format_exc())
                try:
                    self.shot('FAIL-'+name)
                except Exception:
                    pass
            outcome['seconds']=round(time.monotonic()-t,2)
            print(f"{name:14} {'PASS' if outcome['ok'] else 'FAIL'} {outcome['seconds']:5.2f}s {outcome.get('error','')[:640]}",flush=True)
            self.write()
        if self.ctx: self.ctx.close()
        self.write()
        failures=[n for n,v in self.r['tests'].items() if not v['ok']]
        print(f"{len(scenarios)-len(failures)}/{len(scenarios)} passed in {self.r['elapsedSeconds']}s. Issues {len(self.r['issues'])}. Failed {failures}. Report {self.dir}/interaction.json")
        return self.r['ok']

SCENARIOS = ('initial playback sliders transport search scrolling keyboard album actions playlists account '
             'queue window responsive backgrounds api video').split()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--only',help='Comma separated scenario names: '+', '.join(SCENARIOS))
    opts=parser.parse_args()
    scenarios=opts.only.split(',') if opts.only else SCENARIOS
    if set(scenarios)-set(SCENARIOS):
        parser.error('Unknown test in '+str(scenarios))
    with sync_playwright() as p:
        browser=launch(p)
        try:
            suite=Suite(browser,opts)
            ok=suite.run(scenarios)
        finally:
            browser.close()
    return 0 if ok else 1

if __name__=='__main__':
    raise SystemExit(main())
