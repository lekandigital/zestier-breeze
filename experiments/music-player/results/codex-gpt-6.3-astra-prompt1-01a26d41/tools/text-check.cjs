const {chromium}=require('../tmp/text-tools/node_modules/playwright-core');
const fs=require('fs');
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:'/usr/bin/google-chrome-stable',args:['--disable-gpu','--disable-dev-shm-usage','--disable-breakpad','--disable-background-networking']})
const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
const read=name=>fs.readFileSync('src/'+name,'utf8');
const styles=(read('player.css')+read('text.css')).replace('../assets/glass-round.woff2','data:font/woff2;base64,'+fs.readFileSync('assets/glass-round.woff2').toString('base64'))+'#stage{visibility:visible;transform:scale(.5)} body{background:black}'+(process.env.CSS||'');
const script=read('text.js')+';const texts=createText(content,{select(){},seek(){}});const state={index:11,time:54,duration:166,playing:false,lyrics:true};texts.update(state);';
await page.setContent(read('page.html').replace('/*STYLES*/',styles).replace('/*SCRIPT*/',script));
await page.evaluate(()=>document.fonts.ready);
const metrics=await page.evaluate(()=>Array.from(document.querySelectorAll('#title,.metadata,.clock,#tracks,.track:nth-child(n+9) .track-name,.track-length,#lyrics,.cue,.lyric-line')).map(e=>{const r=e.getBoundingClientRect();return[e.id||e.className,e.scrollTop,e.innerText.slice(0,50),...[r.x,r.y,r.width,r.height].map(v=>Math.round(v*20)/10)]}));
console.table(metrics)
await page.mouse.move(5,5)
await page.screenshot({path:'tmp/text-check.png'})
await browser.close()
})().catch(console.error)
