from capture import *
import probe
configs=[['--disable-features=Vulkan','--use-angle=vulkan'],['--use-angle=vulkan','--disable-vulkan-surface','--disable-gpu-compositing'],['--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface','--disable-gpu-watchdog'],['--use-angle=vulkan','--disable-vulkan-surface']]
for conf in configs:
 args[:]=['--force-color-profile=srgb','--enable-gpu','--ignore-gpu-blocklist','--use-gl=angle','--disable-dev-shm-usage']+conf
 print(args,flush=True)
 try:
  with session() as (pg,origin,h,e):
   pg.on('console',lambda m:print(m.type,m.text[:250],flush=True) if m.type!='error' else None)
   pg.goto(origin+'/index.html')
   pg.wait_for_function('window.ready||window.failure',timeout=16500)
   print(pg.evaluate('window.ready||window.failure'),flush=True)
 except Exception as e:print(str(e)[:200])
