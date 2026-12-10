# Render js/lights.js (screen-blended light pass) as an RGB map in 0..1, same formulas as LIGHT_FS.
import re, json
import numpy as np
ROOT='/home/o/aero-glass-benchmark-persist-2026-12-09/entrants/ws-3/'
def load_lights():
    s=open(ROOT+'js/lights.js').read()
    body=s[s.index('export const LIGHTS = ')+len('export const LIGHTS = '):]
    body=body[:body.rindex('];')+1]
    body=re.sub(r'//[^\n]*', '', body)
    body=re.sub(r'(\b[a-zA-Z_]\w*)\s*:', r'"\1":', body)
    body=re.sub(r',\s*([\]}])', r'\1', body)
    return json.loads(body)
def light_map(H=1024, W=1535):
    yy,xx=np.mgrid[0:H,0:W]+0.5
    add=np.zeros((H,W,3))
    for l in load_lights():
        x,y,th,L,w,mode,th2=l['x'],l['y'],l.get('a',0),l.get('L',10),l.get('w',2),l['mode'],l.get('a2',0)
        I=np.array(l['I'] if isinstance(l['I'],list) else [l['I']]*3,float)
        R=60 if mode in ('glow','beam','ray') else 30
        R=max(R, 8*L if mode in ('glow','ray','beam') else 6*w, 4*L if mode=='oval' else 0)
        x0,x1=int(max(0,x-R)),int(min(W,x+R)); y0,y1=int(max(0,y-R)),int(min(H,y+R))
        X=xx[y0:y1,x0:x1]; Y=yy[y0:y1,x0:x1]; dx=X-x; dy=Y-y; r=np.sqrt(dx*dx+dy*dy)
        if mode in ('glow','core'):
            v=np.exp(-r/L) if mode=='glow' else np.exp(-r*r/(2*w*w))
            if th2>0: v=v*np.clip(Y-th2+0.5,0,1)
        elif mode in ('ray','beam'):
            t=np.radians(th); a=dx*np.cos(t)+dy*np.sin(t); b=-dx*np.sin(t)+dy*np.cos(t)
            if mode=='ray':
                v=np.where(a>=0,np.exp(-np.maximum(a,0)/L),np.exp(-(a/w)**2))*np.exp(-(b/w)**2)
            else:
                ww=w*(1+np.maximum(a,0)/L*0.6)
                v=np.where(a>=0,np.exp(-np.maximum(a,0)/L),np.exp(-(a/4)**2))*np.exp(-(b/ww)**2)
        elif mode in ('arc','disc'):
            ang=np.degrees(np.arctan2(dy,dx)); m=np.clip((ang-th)/8,0,1)*np.clip((th2-ang)/8,0,1)
            v=np.exp(-((r-L)/w)**2)*m if mode=='arc' else np.clip((L-r)/3+0.5,0,1)*np.exp(-np.maximum(L-r,0)/w)*m
        elif mode=='oval':
            t=np.radians(th); a=(dx*np.cos(t)+dy*np.sin(t))/L; b=(-dx*np.sin(t)+dy*np.cos(t))/w
            v=np.exp(-0.5*(a*a+b*b))
        else:
            star=np.exp(-np.abs(dy)/(w*0.15))*np.exp(-np.abs(dx)/w)+np.exp(-np.abs(dx)/(w*0.15))*np.exp(-np.abs(dy)/w)
            v=0.6*star+np.exp(-r*r/(w*w*0.25))
        add[y0:y1,x0:x1]+=v[...,None]*I[None,None,:]
    return np.minimum(add,1.0)
def unlit(ref01, Lmap):
    """invert the screen blend: ref = base + L (1 - base)  ->  base = (ref - L) / (1 - L)"""
    return np.clip((ref01-Lmap)/np.maximum(1-Lmap,0.05),0,1)
if __name__=='__main__':
    m=light_map(); print(m.max(), (m.max(2)>0.05).sum())
