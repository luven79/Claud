# autt.py MAPA terén-id : auta, která v modelu stojí aspoň polovinou na trávě, a zeleň kolem nich na podrobném ortofotu
import json,sys,numpy as np,functools
from PIL import Image,ImageFile
from svrl import Mapa
ImageFile.LOAD_TRUNCATED_IMAGES=True
M=Mapa(sys.argv[1]);TID=[int(q) for q in sys.argv[2].split(',')]
Z='/home/user/Claud/zlin3d/';A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4)
P0=np.asarray(Image.open(Z+'zlin_povrch.png'));P1=np.asarray(Image.open(Z+'zlin_zapad_povrch.png'))
def pov(x,z):
    i=np.clip(((z+6800)/2).astype(int),0,4999);w=x<-3500;return np.where(w,P1[i,np.clip(((x+7250)/2).astype(int),0,1874)],P0[i,np.clip(((x+3500)/2).astype(int),0,3749)])
t=np.radians(A[:,2]);c,s=np.cos(t),np.sin(t);x,z=A[:,0]/10,A[:,1]/10
ok=(x>-7240)&(x<3990)&(z>-6790)&(z<3190);n=np.zeros(len(A));b=np.zeros(len(A))
for u in(-1.4,0,1.4):
    for v in(-.75,.75):
        X=x+c*u-s*v;Q=z+s*u+c*v;o=np.zeros(len(A),int);o[ok]=M.body(X[ok],Q[ok]);g=np.isin(o,TID);p=pov(X,Q);n+=g&(p>=4)&ok;b+=g&ok
k=np.flatnonzero(n>=3);print('aut v modelu',ok.sum(),'na trávě',len(k),'na holém terénu',(b>=3).sum())
@functools.lru_cache(30)
def tile(a,b):
    try:return np.asarray(Image.open(f'hi/{a}_{b}.jpg').convert('RGB').resize((2000,2000))).astype('f4')
    except Exception:return None
R=[];ax,az=np.meshgrid(np.arange(-4,4.1,.25),np.arange(-3,3.1,.25));m=(abs(ax)>2.6)|(abs(az)>1.3);ax,az=ax[m],az[m]
for q in k:
    X=x[q]+c[q]*ax-s[q]*az;Q=z[q]+s[q]*ax+c[q]*az;a,d=int(X.mean()//250),int(Q.mean()//250);T=tile(a,d)
    if T is None:R.append((int(q),-1));continue
    p=T[np.clip((Q-d*250)*8,0,1999).astype(int),np.clip((X-a*250)*8,0,1999).astype(int)];R.append((int(q),float(((2*p[:,1]-p[:,0]-p[:,2])/(p.sum(1)+1)>.05).mean())))
g=np.array([r[1] for r in R]);print('ortofoto kolem auta zelené <.25:',((g>=0)&(g<.25)).sum(),' .25-.6:',((g>=.25)&(g<.6)).sum(),' >.6:',(g>=.6).sum(),' bez dlaždice',(g<0).sum())
json.dump([[q,round(float(x[q]),1),round(float(z[q]),1),int(n[q]),round(v,2)] for q,v in R],open('autt.json','w'))
