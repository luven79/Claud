import json,numpy as np
from PIL import Image
Z='/home/user/Claud/zlin3d/';A=json.load(open(Z+'zlin_auta.json'));a=np.array(A['a'],float).reshape(-1,4);x,z,t=a[:,0]/10,a[:,1]/10,np.radians(a[:,2]);c,s=np.cos(t),np.sin(t)
TR=np.load('sv/g/trida3.npy',mmap_mode='r');tr=lambda x,z:TR[np.clip(((z+6800)/.4).astype(int),0,TR.shape[0]-1),np.clip(((x+7260)/.4).astype(int),0,TR.shape[1]-1)]
P=np.hstack([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))]);pv=lambda x,z:P[np.clip(((z+6800)/2).astype(int),0,4999),np.clip(((x+7250)/2).astype(int),0,5624)]
n=np.zeros(len(x),int);g=n.copy();b=n.copy()
for u in(-1.8,-.6,.6,1.8):
    for v in(-.75,.75):
        X,Y=x+c*u-s*v,z+s*u+c*v;k=tr(X,Y);n+=k>0;b+=k==2;g+=(k==0)&(pv(X,Y)>=4)
print('aut',len(x),'celé na nakresleném povrchu',(n==8).sum(),'zčásti',((n>0)&(n<8)).sum(),'mimo',(n==0).sum());print('aspoň 2 z 8 bodů na trávě',(g>=2).sum(),'celá na trávě',(g==8).sum(),'na trávě a zčásti ve vozovce',((g>=2)&(b>0)).sum())
np.save('autr.npy',np.c_[x,z,t,n,b,g])
