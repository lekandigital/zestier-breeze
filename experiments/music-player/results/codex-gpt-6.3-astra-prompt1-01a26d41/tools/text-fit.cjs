const {chromium}= require('../tmp/text-tools/node_modules/playwright-core');
const fs=require('fs');
async function main() {
 const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome-stable',headless:true,args:['--disable-gpu','--disable-dev-shm-usage','--disable-breakpad','--disable-background-networking']})
 const page=await browser.newPage({viewport:{width:696,height:600},deviceScaleFactor:2});
 const fonts=['assets/nunito.woff2','tmp/text-nunito-sans.woff2','tmp/text-quicksand.woff2'].map((f,i)=>'@font-face {font-family:f'+i+';src:url(data:font/woff2;base64,'+fs.readFileSync(f).toString('base64')+');font-weight:200 1000;}').join('\n')
 let config=JSON.parse(fs.readFileSync('tmp/text-fit.json','utf8'));
 for(let i=0;i<config.length;i++) {
  let {family=0,sl=0,wl=0,geometric=false,kerning='auto',text,params}=config[i];
  const pane=(p)=>'<div style="font-size:'+p[0]+'px;font-weight:'+p[1]+';letter-spacing:'+(p[2]??sl)+'px;word-spacing:'+(p[3]??wl)+'px">'+text+'</div>';
  await page.setViewportSize({width:696,height:params.length*48});
  await page.setContent('<style>'+fonts+' body{margin:0;background:black;color:white;}main{font-family:f'+family+';position:absolute;left:0;top:0;width:1392px;transform-origin:0 0;transform:scale(.5);font-kerning:'+kerning+';text-rendering:'+(geometric?'geometricPrecision':'auto')+'}div{padding-left:20px;width:max-content;line-height:96px;white-space:pre;}</style><main>'+params.map(pane).join('')+'</main>');
  await page.evaluate(()=>document.fonts.ready);
  await page.screenshot({path:'tmp/text-test-'+i+'.png'});
 }
 await browser.close()
}
main().catch(console.error)
