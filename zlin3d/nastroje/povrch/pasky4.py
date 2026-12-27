"""Zápis: šedé proužky (pasky2.npy, v<.02) do mapy povrchů: mezi vozovkami asfalt (11), u chodníku dlažba (1)."""
import numpy as np
from PIL import Image
P='/home/user/Claud/zlin3d/zlin_povrch.png';im=Image.open(P);A=np.array(im);S=np.load('pasky2.npy');v,b=S[:,10],S[:,9];m=(v<.02)&((b>75)|(S[:,2]<=.9)&(b>25));n=0
for x,z,w,_,t,nx,nz in S[m][:,:7]:
    k=11 if int(t) in(11,13,31,33) else 1
    for o in(-w/2,0,w/2):
        r,c=int((z+nz*o+6800)//2),int((x+nx*o+3500)//2)
        if 4<=A[r,c]<=10:A[r,c]=k;n+=1
o=Image.fromarray(A,'P');o.putpalette(im.getpalette());o.save(P,optimize=True);print('proužků',m.sum()*2,'m, buněk',n)
