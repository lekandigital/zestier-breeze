"""Optical spacing and rounded display alternates based on Nunito (OFL).
This takes only the original typeface as input. Units are 1/1000 em.
"""
import sys, math
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'tmp/text-libs'))
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

source=TTFont(base/'assets/nunito.woff2')
bold=instantiateVariableFont(source,{'wght':700})
# (advance adjustment, optical center nudge, glyph width adjustment)
spacing={
    ' ':(5,0,0),',':(1,0,0),'H':(-25,-7,-14),'I':(-2,-1,0),'O':(7,-6,27),
    'a':(-9,8,0),'b':(3,1,9),'c':(35,-12,21),'d':(8,4,12),'e':(9,-6,18),
    'g':(1,2,-3),'h':(-19,-2,0),'i':(-10,4,-4),'k':(7,-3,4),'l':(-44,-14,-60),
    'm':(11,2,16),'n':(12,3,6),'o':(14,3,11),'r':(-17,-9,-11),'s':(1,-2,-4),
    't':(-22,7,-46),'u':(2,2,2),'v':(17,0,8),'w':(-61,7,-48),'y':(6,2,9),
    'one.ss01':(0,0,-20),'two':(0,0,12),'three':(0,0,6),'four':(0,0,10),
    'five':(0,2,10),'six':(0,0,12),'zero':(0,2,16),'eight':(0,0,6),'colon':(0,0,9),
}

# Keep the cap O circular and its counter a little taller than wide.
# Smooth quadratic arcs preserve the variation master's node topology.
regular=instantiateVariableFont(source,{'wght':595})
oval={}
for ring,rx,ry,direction in [([0,4,9,13,18],346,352,-1),([18,22,25,29,32],231,260,1)]:
    for j,(a,b) in enumerate(zip(ring,ring[1:])):
        count=b-a-1
        for k in range(count+1):
            theta=(j+(k-.5)/count if k else j)*math.pi/2
            scale=1/math.cos(math.pi/(count*4)) if k else 1
            new_x=384+direction*scale*rx*math.sin(theta)
            new_y=332-scale*ry*math.cos(theta)
            x,y=regular['glyf']['O'].coordinates[a+k]
            oval[a+k]=(new_x-x,new_y-y)

for key,(advance,shift,width) in spacing.items():
    glyph=source.getBestCmap()[ord(key)] if len(key)==1 else 'glyph00066' if key=='one.ss01' else key
    baseGlyph=source['glyf'][glyph]
    master=bold['glyf'][glyph]
    if master.numberOfContours:
        mid=(master.xMin+master.xMax)/2
        for i,(x,y) in enumerate(master.coordinates):
            dx=(x-mid)*width/(master.xMax-master.xMin)
            dy=0
            # Compact shoulder on l, with a short rounded terminal.
            if key=='l':
                dx=30-max(0,min(1,(x-182)/130))*60
            # The t has a shorter foot and narrow crossbar.
            elif key=='t':
                dx=min(23,max(-23,(180-x)*.21))
                if 3<=i<=5 or 13<=i<=17: dx=12
                if 18<=i<=21 or 29<=i<=31: dx=12
                if i in (16,17,18): dy=1
                if 33<=i<=44:
                    dy+=10*max(0,min(1,(x-315)/45))
                if 35<=i<=43:
                    dx-=8
                if 31<=i<=44 or i<3: dy+=1
                if 5<=i<=13 or 21<=i<=29:dy-=4
            # Slant e's crossbar slightly upwards.
            elif key=='e':
                if 12<=i<=21: dy=(x-330)*.079-10
                if 35<=i<=42: dx-=11
                if 35<=i<=42: dy-=5
            elif key=='a':
                # Round the lower counter and set the upper terminal at an angle.
                if 25<=i<=39:
                    dy+=-8*max(0,min(1,(247-x)/105))
                    if i>=29 and i<=35: dx+=11
                if i==8: dx-=100;dy+=12
                if 9<=i<=10: dy-=28
                if i==11: dx-=46;dy-=9
                if i==7:dx-=24;dy+=10
                if 12<=i<=13:dy+=6
                if 15<=i<=19:dy-=2
            elif key=='y':
                # Curl the descender back towards the left.
                if i<5:
                    dx-=69
                if i==5:
                    baseGlyph.flags[i]&=~1
                    dx=-61;dy=-136
                if i==6: dx+=21;dy+=24
                if i==25: dx+=23;dy+=45
                if i==26: dy+=5
                if i==27: dx-=33
            elif key=='k':
                if 13<=i<=20:dx-=14
                if 23<=i<=30:dy+=4
                if 11<=i<=12 or 31<=i<=32:dy+=20
                if i==21:dy+=30
            elif key=='O':
                if 6<=i<=12 or 23<=i<=28:dy-=10
            elif key in ('I','H'):
                if y>550:dy-=20
            elif key=='colon':
                dy=(99 if i<12 else 111)
                if i<12:dy+=(y-70)*.045
                else:dy+=(y-420)*.045
            elif key=='w':
                # Keep the thickness of the diagonal strokes.
                if 4<=i<=11: dx=21
                elif 23<=i<=30: dx=-21
            elif key=='two':
                if 13<=i<=25: dy-=max(0,20-(x-111)*.04)
                if 16<=i<=22: dx-=3
                if 5<=i<=7 or 30<=i<=34: dx-=5
            elif key=='four':
                if 5<=i<=13:dx-=9
                if i>=31:dy+=7
            elif key=='six':
                if 10<=i<=18:dx-=10;dy-=7
                if i>=39:dx-=7
            elif key=='one.ss01':
                if 6<=i<=12: dy=-36
                if y<100:dy+=5
            if key.isdigit() or key in ('one.ss01','two','three','four','five','six','zero','eight'):
                dy+=5-.022*(y-100)
            elif y>500 and key not in ('t','I','H'):
                dy-=.108*(y-500)
            if key.isalpha() and len(key)==1:
                dy-=3
                if y<75:dy-=4
                if 395<y<=500:dy+=2
            # Compact descenders and the right tip of t.
            if key=='t':
                if 33<=i<=41:dy-=min(16,max(0,(x-300)*.24))
                if 36<=i<=42:dx+=3
                if 14<=i<=20:dy-=9
                if 21<=i<=29 or 6<=i<=13:dy-=4
            if key=='w':
                if i in (0,1,2,3,4,5,6,7,8,9,10,11,12,13):dx-=4
                if i in (21,22,23,24,25,26,27,28,29,30,31,32,33,34):dx+=4
                if i in (0,1,2,3,31,32,33,34,35,36,37,40,41,42):dy-=2
                if i in (38,39):dy+=11
            if key=='y':
                if i in (0,1,2,3,4):dx+=21;dy+=4
                if i==5:dy+=17
                if i==6:dx-=14
            if key=='O':
                dx,dy=oval[i]
                dx-=advance*.5+shift
            if key=='k':
                if i in (21,22):dx+=29;dy-=7
                if i==31:dx+=49;dy-=44
                if i==32:dy-=88
                if i in (11,12):dy-=12
                if 13<=i<=20:dx+=7;dy-=3
            # Ease between the bowl and the foot at display sizes.
            if key=='a':
                if 39<=i<=48:dx-=4
                if i in (23,24,25):dx-=6
                if i in (26,27,28):dy+=4
                if i in (29,30,31):dy-=8
                if i in (4,5,6,7,8):dy-=5
                if i in (3,4,5):dx-=4
                if i==8:dx+=9
                if i==9:dy-=13
                if i==10:dy-=9
                if i==11:dx-=12;dy+=9
                if i==12:dx-=9;dy-=7
                if i in (14,15,16):dx-=6
                if i in (19,20,21):dx+=4
                if i in (49,50,51,52):dy-=15;dx-=5
                if i==53:dx+=10;dy-=3
            elif key=='l':
                if i in (13,14,15,16,17,18):dy+=6
                if i in (18,19,20,21):dx+=6
                if i in (1,2):dx-=11;dy-=9
            # Optical corrections for rounded terminals at display sizes.
            if key=='t':
                if 0<=i<=4 or i==44:dx-=8
                if i in (1,2): dy-=9
                if i in (6,7,8,9,10,11,12):dx-=6
                if i in (22,23,24,25,26,27,28):dx-=10
                if 31<=i<=36: dx-=5
                if 36<=i<=42: dx-=4
                if i in (37,38): dy-=2
                if i==42:dy-=8
                if i==43:dy-=6
                if i in (14,15,16,17,18,19,20):dx-=4
            if key=='a':
                if i in (9,10,11):dy+=9
                if i in (11,12):dx-=23
                if i in (12,13):dy+=6
                if i in (6,7,8):dx-=11
                if i in (7,8):dy+=4
                if i in (30,31,32,33,34,35):dx-=11
                if i in (30,31,32,33):dy+=1
                if i in (29,30):dy+=8
                if 17<=i<=20: dy-=2
                if i in (49,50,51,52):dy+=6
                if i in (41,42,43,44):dx+=1
            if key=='w':
                if 4<=i<=11:dx+=6
                if 23<=i<=30:dx-=6
                if i in (12,13,21,22):dy+=6
                if i in (38,39):dy+=10
                if i in (14,15,16):dx-=3
                if i in (18,19,20):dx+=3
            if key=='k':
                if i in (11,12):dy-=14
                if i in (13,14):dx+=2
                if 20<=i<=22:dx-=10
                if 23<=i<=30:dx+=8
                if i==31:dy+=4
            if key=='e':
                if i in range(35,43):dx-=6
                if 12<=i<=21:dy+=5
            if key in ('b','d','k') and y>550:dy-=4
            if key=='colon':dy+=8
            if key=='four':dx-=5
            bx,by=baseGlyph.coordinates[i]
            baseGlyph.coordinates[i]=(round(bx+dx+advance*.5+shift),round(by+dy))
        baseGlyph.recalcBounds(source['glyf'])
    old,lsb=source['hmtx'][glyph]
    source['hmtx'][glyph]=(old+advance,getattr(baseGlyph,'xMin',lsb))

for rec in source['name'].names:
    value=rec.toUnicode()
    if rec.nameID in (1,3,4,6,16,17,25):
        rec.string=value.replace('Nunito','GlassRound').encode(rec.getEncoding())
# Retain the complete license when the typeface travels inside the HTML.
source['name'].setName((base/'assets/nunito-LICENSE.txt').read_text(),13,3,1,0x409)
source.flavor='woff2' 
source.save(base/'assets/glass-round.woff2')
