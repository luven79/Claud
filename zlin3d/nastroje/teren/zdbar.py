"""Barva plochy nad opěrnou zdí podle mapy povrchů (1 dlažba, 2 asfalt, 3 tráva) – třetí hodnota zdi v zlin_zdi.json; po resit.py"""
import json,numpy as np
from PIL import Image
Z='/home/user/Claud/zlin3d/';J=json.load(open(Z+'zlin_zdi.json'));G=np.load('t5/G0.npy');A=np.array(Image.open(Z+'zlin_povrch.png'));B=np.array(Image.open(Z+'zlin_zapad_povrch.png'))
def h(x,z):return G[int((z+6800)/2),int((x+7250)/2)]
def s(x,z):
    r=int((z+6800)/2);return A[r,int((x+3500)/2)] if x>=-3500 else B[r,int((x+7250)/2)]
n={}
for w in J['w']:
    if not w[2]:continue
    q=np.array(w[0]).reshape(-1,2);P=[[],[]];H=[0,0]
    for a,b in zip(q,q[1:]):
        L=np.hypot(*(b-a))
        if L<.1:continue
        u=(b-a)/L
        for t in np.arange(min(.5,L/2),L,1):
            for k,sg in enumerate((1,-1)):
                m=np.array([-u[1],u[0]])*sg;P[k].append(s(*(a+u*t+m*3)));H[k]+=h(*(a+u*t+m*4))
    v=np.bincount(P[int(H[1]>H[0])],minlength=12);w[2]=int(np.argmax([v[1:4].sum(),v[11],v[4:11].sum()]))+1;n[w[2]]=n.get(w[2],0)+1
print('barvy zdí',n);json.dump(J,open(Z+'zlin_zdi.json','w'),separators=(',',':'))
