from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import sys
out=Path(__file__).resolve().parents[1]/'artifacts'/sys.argv[1]
groups=[
 ['hover','pressed','following','hidden','scrub','repeat','tracks-scroll','selected','lyrics-scroll','lyric-click','focus','focus-play'],
 ['menu','white','black','spectrum','file-colorful','drop-colorful','file-moving','drop-moving','video-1','video-2','canvas-1','canvas-2'],
 ['image','load-error','canvas-recovery','original-again','portrait','portrait-interaction','landscape','landscape-interaction']
]
for i,group in enumerate(groups):
 size=(562,316)
 sheet=Image.new('RGB',(3*572, ((len(group)+2)//3)*350),'#10151a')
 draw=ImageDraw.Draw(sheet)
 for j,name in enumerate(group):
  a=Image.open(out/(name+'.png'))
  a.thumbnail(size,Image.Resampling.LANCZOS)
  x,y=(j%3)*572,(j//3)*350
  sheet.paste(a,(x+(572-a.width)//2,y+4));draw.text((x+8,y+325),name,fill='white')
 sheet.save(out/('states-'+str(i+1)+'.png'))
