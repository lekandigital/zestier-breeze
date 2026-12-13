// Deterministic CPU export of the independently authored SVG overlay.
const fs = require("node:fs");
const {Resvg} = require('@resvg/resvg-js');
const scale = Number(process.argv[2] || 3);
let vector = fs.readFileSync("public/icons.svg","utf8");
if(process.argv.includes('--bare')) vector=vector.replace(/ filter="[^"]*"/g, '');
const renderer = new Resvg(vector, {fitTo:{mode:'zoom',value:scale},font:{loadSystemFonts:false}});
process.stdout.write(renderer.render().pixels);
