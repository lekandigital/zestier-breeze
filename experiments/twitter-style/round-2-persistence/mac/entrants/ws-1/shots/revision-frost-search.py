exec(open('shots/revision-frost-match.py').read().split('for low, high')[0])
def rank(r, s, offset):
    xx,yy = offset
    r-=r.mean()
    a,b=s.shape
    t=np.zeros((a,b))
    t[:r.shape[0],:r.shape[1]]=r
    cc=np.fft.irfft2(np.fft.rfft2(s)*np.conj(np.fft.rfft2(t)),s=s.shape)[:a-r.shape[0]+1,:b-r.shape[1]+1]
    def win_sum(m):
        hh,ww=r.shape
        it=np.pad(m,((1,0),(1,0))).cumsum(0).cumsum(1)
        return it[hh:,ww:]-it[:-hh,ww:]-it[hh:,:-ww]+it[:-hh,:-ww]
    v=win_sum(s**2)-win_sum(s)**2/r.size
    if ww:=min(cc.shape): pass
    strength=(np.sqrt(v.clip(.1)/r.size)/4.).clip(0,1)
    c=cc/(np.sqrt(v.clip(.1)*np.sum(r**2)))*strength
    bi=np.unravel_index(np.argmax(c),c.shape)
    return (c[bi],bi[1]+xx,bi[0]+yy, cc[bi]/v[bi])
regions=[(987,320,98,72),(1010,427,88,70),(1036,500,88,75),(963,626,140,76),(453,661,98,70),
         (1160,438,79,85),(1410,530,95,85),(1380,642,98,90)]
rw=img_highpasses(R,3.0,38,0)
dw=img_highpasses(D,3.0,38,0)
whole=(300,210,1500,790)
for x,y,w,h in regions:
    rr=rw[y-h//2:y+h//2:2,x-w//2:x+w//2:2].copy()
    dd=dw[y-h//2:y+h//2:2,x-w//2:x+w//2:2]
    m=abs(np.asarray(R.getchannel(0),dtype=float)[y-h//2:y+h//2:2,x-w//2:x+w//2:2]-210)>45
    rr[m]=dd[m]=0
    rr=rr-dd*.8
    rs=[]
    for ax in [.53,.66,.8,1,1.2,1.48]:
      for ay in [.53,.66,.8,1,1.2,1.48]:
       # Resample and take the source bandpass at the target scale.
       im=W.crop(whole).resize((int((whole[2]-whole[0])/ax/2),int((whole[3]-whole[1])/ay/2)),Image.Resampling.BILINEAR)
       sw=img_highpasses(im,1.75,19,0)
       for flip in [False,True]:
        rankout=rank(rr.copy(),sw[:,::-1] if flip else sw,(0,0))
        score,px,py,coef=rankout
        sourceX=(sw.shape[1]-px-w/4 if flip else px+w/4)*ax*2+whole[0]
        sourceY=(py+h/4)*ay*2+whole[1]
        rs.append((round(score,3),round(sourceX),round(sourceY),ax,ay,flip,round(coef,3)))
    rs.sort(reverse=True)
    print((x,y,w,h),rs[:8])
