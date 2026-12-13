from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import sys
out=Path(sys.argv[1])
items=[
 ('playing-play', 'Playback'),('album-menu','Album menu'),('playlist-dialog','Creating a playlist'),
 ('search-results','Search'),('playlist-view','Playlist'),('device-menu','Device selector'),
 ('background-white','White'),('background-black','Black'),('pattern-landscape','Wide window'),
 ('api-canvas-1','Live canvas'),('api-video-2','Playing video'),('portrait-menu','Portrait window')
]
image=Image.new('RGB',(3*612,4*498),'#10151a')
draw=ImageDraw.Draw(image)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
for i,(name,label) in enumerate(items):
  x,y=(i%3)*612,(i//3)*498
  frame=Image.open(out/(name+'.jpg'))
  frame=ImageOps.contain(frame,(592,440),Image.Resampling.LANCZOS)
  image.paste(frame,(x+(612-frame.width)//2,y+44+(440-frame.height)//2))
  draw.text((x+10,y+9),label,fill='#eaf8ff',font=font)
image.save(out/'interaction-states.jpg',quality=96)

