import json,sys,numpy as np
sys.argv=['x'];exec(open('hra78.py').read().split("def rozhod")[0])
import cv2
from PIL import Image,ImageDraw
import osy73m as M;M.init()
S=np.load('srfk.npy')[260:]
w=json.load(open('/home/user/Claud/zlin3d/zlin_ulice.json'));w0=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
P=[]
for r in w+[q for q in w0['r'] if q[0] not in('rail','footway','path','track')]:
    a=np.array(r[-1] if isinstance(r[-1],list) else r[3],float).ravel()
    a=a[:len(a)//2*2].reshape(-1,2)
    for p,q in zip(a,a[1:]):
        n=max(1,int(np.hypot(*(q-p))/3));P+=[p+(q-p)*k/n for k in range(n)]
from scipy.spatial import cKDTree
d=cKDTree(np.array(P)).query(S[:,:2])[0];ok=(d<16)&(S[:,0]>-7255)
B=np.array([parc(x,z) if 0 else 0 for x,z in S[:,:2]])
# světlý kontrast u bodu: bílé pruhy
v=[]
for x,z in S[:,:2]:
    g=np.arange(-3,3,.2);X,Z=np.meshgrid(x+g,z+g);C=np.nan_to_num(M.smp(X,Z));L=C.mean(-1);sat=(C.max(-1)-C.min(-1))[L>np.percentile(L,75)].mean();v.append((np.percentile(L,93)-np.percentile(L,40),sat,C[...,1].mean()-C[...,[0,2]].mean()))
v=np.array(v);ok&=(v[:,0]>22)&(v[:,2]<4);S=S[ok];print(len(S));np.save('srfk2.npy',S);O=[]
for n,(x,z,a,p) in enumerate(S[:320]):
    g=np.arange(-8,8,.15);X,Z=np.meshgrid(x+g,z+g);I=Image.fromarray(np.clip(255*(np.nan_to_num(M.smp(X,Z))/255)**.6,0,255).astype('u1'));ImageDraw.Draw(I).text((2,2),str(n),fill=(255,255,0));O.append(np.pad(np.array(I),((0,2),(0,2),(0,0))))
w=18
while len(O)%w:O.append(np.zeros_like(O[0]))
Image.fromarray(np.vstack([np.hstack(O[k:k+w]) for k in range(0,len(O),w)])).save('srfk2.jpg',quality=85)
