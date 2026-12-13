// A classic script with its two WebGL textures inline also works when opened via file://.
require('esbuild').buildSync({
 entryPoints:['glass.js'],bundle:true, minify:true, format:'iife',
 loader:{'.glsl':'text','.jpeg':'dataurl','.png':'dataurl'},outfile:'vendor/glass.min.js'
});
