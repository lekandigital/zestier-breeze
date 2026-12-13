from PIL import Image
import sys,numpy as np
ref=np.array(Image.open('targets/reference.png')).astype(float)
im=np.array(Image.open('checks/'+sys.argv[1]+'.png').convert('RGB')).astype(float)
def diff(xs,ys,r=0):
    print("TARGET minus DEMO")
    print('      '+' '.join('%15s'%x for x in xs))
    for y in ys:
        out=[]
        for x in xs:
            s=np.s_[y-r:y+r+1,x-r:x+r+1]
            a,b=ref[s].mean((0,1)),im[s].mean((0,1))
            out.append(('%+4d%+4d%+4d'%tuple(np.round(a-b))).rjust(15))
        print('%4d '%y,' '.join(out))
def details(xs,ys):
    print("target|demo (hex)",xs)
    for y in ys:
        print('%4d'%y,' '.join(('%02x%02x%02x|%02x%02x%02x'%tuple([*ref[y,x].astype(int),*im[y,x].astype(int)])) for x in xs))
if __name__=='__main__':
    diff([1040,1066,1095,1120,1160,1200,1250,1300,1345,1370,1398],[36,39,42,44,46,49,53,57,63,69,73,76,79,81,83,85,87,91])
    details([1067,1120,1220,1300,1369],[35,40,41,42,43,44,45,46,47,50,55,63,70,76,79,80,81,82,83,84,85,89])

