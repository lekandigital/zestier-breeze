from PIL import Image, ImageFilter
import numpy as np
R = Image.open("reference/reference-full.png").convert("RGB")
D = Image.open("review-1/full.png").convert("RGB")
W = Image.open("assets/wallpaper.png").convert("RGB")
shape = (1024, 1535)
def img_highpasses(im, low, high, c):
    channel = im.getchannel(c)
    return np.asarray(channel.filter(ImageFilter.GaussianBlur(low)), dtype=float)-np.asarray(channel.filter(ImageFilter.GaussianBlur(high)), dtype=float)
def normxcor(reference, target, x,y,w,h, limit=101):
    r = reference[y-h//2:y+h//2, x-w//2:x+w//2].copy()
    xx, yy = x-w//2, y-h//2
    bx,by = max(0,xx-limit),max(0,yy-limit)
    patch = target[by:yy+len(r)+limit,bx:xx+r.shape[1]+limit]
    r -= r.mean()
    a, b = patch.shape
    t = np.zeros((a,b))
    t[:r.shape[0],:r.shape[1]] = r
    cors = np.fft.irfft2(np.fft.rfft2(patch)*np.conj(np.fft.rfft2(t)), s=patch.shape)[:a-r.shape[0]+1,:b-r.shape[1]+1]
    def win_totals(p):
        sh, sw = r.shape
        integral = np.pad(p, ((1,0),(1,0))).cumsum(0).cumsum(1)
        return integral[sh:,sw:] - integral[sh:,:-sw] - integral[:-sh,sw:] + integral[:-sh,:-sw]
    denom = np.sqrt(((win_totals(patch**2)-win_totals(patch)**2/r.size).clip(.1))*np.sum(r**2))
    c = cors/denom
    best = np.unravel_index(np.argmax(c), c.shape)
    return (best[1]+bx-xx,best[0]+by-yy,round(c[best],3),round(c[yy-by,xx-bx],3),round(r.std(),3))
for low, high in [(4,28), (7,59)]:
    for c in [0]:
      r,w,d=[img_highpasses(i,low,high,c) for i in [R,W,D]]
      print(low,high)
      for y in [132,164,192,315,355,386,438,467,512,542,586,624,683,723,763]:
        xs = [478,565,655,750,825,905,975,1042,1175,1240,1320,1400]
        print(y, '  '.join(f'{x}:{normxcor(r,w,x,y,56,42)[:4]}' for x in xs))
