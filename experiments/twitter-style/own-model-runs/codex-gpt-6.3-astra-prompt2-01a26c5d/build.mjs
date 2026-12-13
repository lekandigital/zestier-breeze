import {build} from "esbuild";
import {readFileSync, writeFileSync, existsSync} from "node:fs";
const read = f=>readFileSync(f, 'utf8');
const svgSafe = (js)=>js.replaceAll(/<\/script/gi,'<\\/script');
const {outputFiles} = await build({
  entryPoints: ['src/app.js'], bundle:true, format:'iife', target:'es2020',
  write:false,minify:true,legalComments:'inline',loader:{'.png':'dataurl','.glsl':'text'}
});
const styles=['main','controls','fallback'].map(f=>'src/'+f+'.css').filter(existsSync).map(read).join('\n');
const html=read('src/page.html').replace('/*STYLES*/',()=>styles)
  .replace('/*APP*/',()=>svgSafe(outputFiles[0].text))
  .replace('<!--LICENSE-->',()=> '<!-- Three.js 0.180.0\n'+read('vendor/three-0.180.0/LICENSE')+'-->');
writeFileSync('index.html',html);

