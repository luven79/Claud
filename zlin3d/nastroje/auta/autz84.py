import json,numpy as np
from scipy.ndimage import distance_transform_edt as edt
A=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'];a=np.array(A,float).reshape(-1,4);x,z=a[:,0]/10,a[:,1]/10;t=np.radians(a[:,2])
M=np.load('hrM.npy',mmap_mode='r');R=np.load('skR.npy',mmap_mode='r');g=np.zeros(len(a));gg=np.zeros(len(a));r=np.zeros(len(a))
def at(Q,X,Z):return Q[np.clip(((Z+6800)*2).astype(int),0,19999),np.clip(((X+7250)*2).astype(int),0,22499)]
n=0
for u in np.linspace(-2,2,5):
    for v in(-.7,0,.7):
        X=x+u*np.cos(t)-v*np.sin(t);Z=z+u*np.sin(t)+v*np.cos(t);X2=x+u*np.sin(t)+v*np.cos(t);Z2=z+u*np.cos(t)-v*np.sin(t);g+=np.minimum(at(M,X,Z)>0,at(M,X2,Z2)>0);n+=1
g/=n
for k in range(48):
    q=k*np.pi/8;d=[3.5,5,6.5][k//16];X=x+d*np.cos(q);Z=z+d*np.sin(q);gg+=at(M,X,Z)>0;r+=at(R,X,Z)>0
gg/=48;b=(g>.6)&(r==0);print('na trávě a mimo cesty',b.sum(),'zcela v trávě',(b&(gg>.85)).sum());i=np.where(b)[0];i=i[np.argsort(-gg[i])]
json.dump([[int(k),float(x[k]),float(z[k]),float(a[k,2]),round(float(gg[k]),2)] for k in i],open('autz84.json','w'))
for k in i[:20]:print(k,x[k],z[k],gg[k].round(2))
for X,Z in((559.5,304.7),(703.9,335.9)):
    k=np.argmin(np.hypot(x-X,z-Z));print('hledané',k,x[k],z[k],g[k],gg[k],r[k])
