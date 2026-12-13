const assert=require('assert').strict;
const {chromium}=require('../tmp/text-tools/node_modules/playwright-core');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/usr/bin/google-chrome-stable',args:['--disable-gpu','--disable-dev-shm-usage','--disable-breakpad','--disable-background-networking']})
 try{
 const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
 const read=name=>fs.readFileSync('src/'+name,'utf8')
 const styles=(read('player.css')+read('text.css')).replace('../assets/glass-round.woff2','data:font/woff2;base64,'+fs.readFileSync('assets/glass-round.woff2').toString('base64'))+'#stage{visibility:visible;transform:scale(.5)} body{background:black}';
 const script=read('text.js')+`;const state={index:11,time:54,duration:166,playing:false,lyrics:true};
 const texts=createText(content,{
  select(i){Object.assign(state,{index:i,time:0,duration:TRACKS[i].duration,playing:true});texts.update(state);},
  seek(time){state.time=time;texts.update(state);}
 });texts.update(state);`;
 await page.setContent(read('page.html').replace('/*STYLES*/',styles).replace('/*SCRIPT*/',script));
 await page.evaluate(()=>document.fonts.ready);
 assert.equal(await page.locator('#tracks').evaluate(e=>e.scrollTop),2039);
 await page.mouse.move(800,670);
 await page.mouse.wheel(0,-5000);
 await page.waitForTimeout(250);
 const first=await page.locator('.track-name').first().boundingBox();
 assert(first.y>=422);
 await page.mouse.click(first.x+20,first.y+20);
 assert.equal(await page.locator('#title').textContent(),'endless');
 await page.keyboard.press('ArrowDown');
 await page.keyboard.press('Enter');
 assert.equal(await page.locator('#title').textContent(),'thank you for recording');
 await page.keyboard.press('End');
 await page.keyboard.press('Space');
 assert.equal(await page.locator('#title').textContent(),'blade bird');
 await page.keyboard.press('ArrowUp');
 await page.keyboard.press('Enter');
 assert.equal(await page.locator('#title').textContent(),'want to wanna come back');
 await page.evaluate(()=>{state.time=54;texts.update(state);});
 await page.waitForTimeout(900);
 const front=await page.locator('#lyrics').evaluate(e=>e.scrollTop);
 await page.mouse.move(1330,650);
 await page.mouse.wheel(0,-1000);
 await page.waitForTimeout(250);
 assert((await page.locator('#lyrics').evaluate(e=>e.scrollTop))<front);
 await page.waitForTimeout(3500);
 assert.equal(await page.locator('#lyrics').evaluate(e=>e.scrollTop),front);
 await page.locator('.cue').nth(4).click();
 await page.waitForTimeout(800);
 assert.equal(await page.locator('#elapsed').textContent(),'0:56');
 assert.equal(await page.locator('.cue[aria-current=true]').getAttribute('data-index'),'4');
 await page.keyboard.press('Home');
 await page.keyboard.press('Enter');
 await page.waitForTimeout(750);
 assert.equal(await page.locator('#elapsed').textContent(),'0:00');
 const ranges=await page.evaluate(()=>{
  const out=[];
  for(let i=0;i<166;i+=.5){
   state.time=i;texts.update(state);
   const b=lyrics.querySelector('[aria-current=true]'), width=b.firstElementChild.offsetWidth;
   if(!out.length||out.at(-1)[0]!==b.dataset.index) out.push([b.dataset.index, width, getComputedStyle(b.querySelector('.lyric-line'),'::after').maskImage]);
  }
  return out;
 });
 for(const [index,w,mask] of ranges){ assert(w<757); assert(mask!=='none');}
 assert.equal(ranges.length,6);
 console.log('Passed first row, wheel, keyboard, navigation through tracks 1, 2, 13 and 12, lyric auto-follow after wheel, lyric click seeking, all group widths + dynamic masks',ranges)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
