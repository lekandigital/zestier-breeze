"""Create comparison galleries and verification records outside public."""
import sys,subprocess
from pathlib import Path
from capture import root
import shutil
dest=sys.argv[1]; out=root/'artifacts'/dest
def run(script,*args,log=None):
 with (out/(log or 'report-generation.log')).open('a') as f:
    subprocess.run([sys.executable,script,*args],check=True,stdout=f)
run('tools/report4.py',dest)
run('tools/peaks4.py',dest)
run('tools/detail4.py',dest)
run('tools/focus-proof.py',dest)
run('artifacts/fix4/borders/calibrated/compare.py',str(out/'browser.png'),out.name+'-',log='rims.log')
for t in ('glyphs','actions'):
 run('artifacts/fix4/'+t+'/actual.py',str(out/'browser.png'),log=t+'.log')
 shutil.copytree(out.parent/t/'browser'/out.name,out/'detail'/t,dirs_exist_ok=True)
run('tools/evidence4.py',dest)
run('tools/live-proof4.py',dest)
run('tools/results4.py',dest)
run('tools/bundle4.py',dest)
