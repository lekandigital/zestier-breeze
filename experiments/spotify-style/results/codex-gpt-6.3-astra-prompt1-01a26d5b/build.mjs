import {readFileSync as read,writeFileSync as write,existsSync,copyFileSync, mkdirSync} from 'node:fs'
import {buildSync} from 'esbuild'
const utf=file=>read(file,'utf8')
const src=file=>existsSync('src/'+file)?utf('src/'+file):''
const data=(file,type)=>'data:'+type+';base64,'+read(file).toString('base64')
const assets={}
for (const f of Object.keys(JSON.parse(utf('assets/images/positions.json')))) assets[f]=data('assets/images/'+f,'image/png')
let fonts=`@font-face{font-family:'Aero Title';font-weight:700;src:url(${data('assets/fonts/aero-title.woff2','font/woff2')}) format('woff2')}`
mkdirSync('dist/licenses',{recursive:true})
for(const [family,name] of Object.entries({Inter:'inter',Figtree:'figtree',Albert:'albert-sans'})){
 const dir='node_modules/@fontsource-variable/'+name+'/'
 const font=data(dir+'files/'+name+'-latin-wght-normal.woff2','font/woff2')
 fonts+="@font-face{font-family:"+family+";font-weight:100 900;src:url("+font+") format('woff2');font-display:block}\n"
 if(existsSync(dir+'LICENSE'))copyFileSync(dir+'LICENSE','dist/licenses/'+name+'.txt')
}
for(const pkg of ['fflate','three'])copyFileSync('node_modules/'+pkg+'/LICENSE','dist/licenses/'+pkg+'.txt')
const js=[
 'import * as THREE from "three";import {zipSync,strToU8} from "fflate";window.fflate={zipSync,strToU8};',
 'const assets='+JSON.stringify(assets)+'; window.art=name=>assets[name]; const wallpaper='+JSON.stringify(data('assets/background.jpeg','image/jpeg'))+';',
 'const fragmentSrc='+JSON.stringify(src('optics.glsl').replace('/*PLAYER*/',src('player.glsl')))+';',
 ...['icons.js','page.js','glass.js','app.js','background.js'].map(src)
].join('\n;\n')
const r=buildSync({stdin:{contents:js,resolveDir:process.cwd()},bundle:true,format:'iife',target:'chrome110',minify:true,write:false})
write('dist/aero.js',r.outputFiles[0].contents)
write('dist/index.html','<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Spotify · A Girl Like Me</title><link rel="icon" href="data:,"><style>'+fonts+src('layout.css')+src('title.css')+src('fine.css')+src('typography.css')+src('views.css')+'</style></head><body><script src="./aero.js"></script></body></html>')
