"""kerp.py – ke/*.json -> zlin_kere.png: 1. záznam počty (stromy 24 b, keře 24 b), pak po 6 bajtech: x*4 (16 b, od -7260), z*4 (16 b, od -6800), dva bajty tvaru
strom: poloměr (0,45 m po kroku od 1) 4 b | odstín 4 b ; výška 0,2 m 8 b.  keř: poloměr 0,6 + 0,18n 4 b | výška 0,6 + 0,26n 4 b ; barva 3 b | natočení 5 b"""
import json,glob,numpy as np
from PIL import Image
T=[];B=[]
for f in sorted(glob.glob('ke/*.json')):
    o=json.load(open(f));T+=o['t'];B+=o['b']
T=np.array(T,float);B=np.array(B,float);print(len(T),len(B))
print('strom r,h',np.percentile(T[:,3],[1,50,99]),np.percentile(T[:,2],[1,50,99]),'ker r,h',np.percentile(B[:,2],[1,50,99]),np.percentile(B[:,3],[1,50,99]),'jas',np.percentile(B[:,4],[5,25,50,75,95]),np.percentile(B[:,5],[5,25,50,75,95]))
rng=np.random.default_rng(5);I=lambda a:np.round(a).astype(int)
def zap(x,z,a,b):
    x=I((x+7260)*4);z=I((z+6800)*4);return np.stack([x>>8,x&255,z>>8,z&255,a,b],1)
t=zap(T[:,0],T[:,1],np.clip(I((T[:,3]-1)/.45),0,15)<<4|np.clip(I((T[:,5]-25)/5),0,15),np.clip(I(T[:,2]*5),0,255))
br,rb=B[:,4],B[:,5];c=np.where(rb>.1,3,np.where(br<38,2,np.where(br<58,0,np.where(br<82,1,3))))
b=zap(B[:,0],B[:,1],np.clip(I((B[:,2]-.6)/.18),0,15)<<4|np.clip(I((B[:,3]-.6)/.26),0,15),c<<5|rng.integers(0,32,len(B)))
h=np.array([[len(t)>>16,len(t)>>8&255,len(t)&255,len(b)>>16,len(b)>>8&255,len(b)&255]]);A=np.vstack([h,t,b]).astype('u1').reshape(-1,3);W=512;n=-(-len(A)//W);A=np.vstack([A,np.zeros((n*W-len(A),3),'u1')]).reshape(n,W,3)
Image.fromarray(A).save('/home/user/Claud/zlin3d/zlin_kere.png',optimize=True);print(A.shape,np.bincount(c),__import__('os').path.getsize('/home/user/Claud/zlin3d/zlin_kere.png'))
