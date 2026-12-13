import json
prims=json.load(open('/home/o/aero-glass-benchmark-persist-2026-12-09/scratch/ws-3/tools/lights_fitted.json'))
prims=[p for p in prims if p['I']>0.004]
out="""// Light primitives drawn over the finished glass (stage px, see LIGHT_FS in glass-webgl.js).
//   glow  exp(-r/L)            core   gaussian, width w
//   ray   one-sided streak from (x, y) at angle a (deg), falloff L, half-width w
//   beam  soft widening shaft  arc    ring of radius L, width w, between angles a..a2
//   disc  inside of a big circle fading over w      spark  four-point star of size w
// Intensities were tuned against the mockup's sun glints.
export const LIGHT_TINT = [0.93, 0.97, 1.0];
export const LIGHTS = [
"""
for p in prims:
    keys=['mode','x','y','a','L','w','a2','I']
    out+='  { '+', '.join(f"{k}: {json.dumps(p[k])}" for k in keys if k in p)+' },\n'
out+='];\n'
open('/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/js/lights.js','w').write(out)
print(len(prims),'lights')
