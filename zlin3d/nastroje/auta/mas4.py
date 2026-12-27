"""Maska povrchu modelu po 1 m pro dlaždice dl4: 1 silnice, 2 chodník, 3 obrubník, 4 zpevněný terén, 5 zeleň, 6 ostatní (domy) -> dlm.npy"""
import numpy as np
from multiprocessing import Pool
from PIL import Image
from svrl import *
M=Mapa('sv/s');mat=lambda col,po:[k+1 for k,l in enumerate(M.L) if l[3]==po and l[6] and l[6][2] and all(abs(a-b)<400 for a,b in zip(l[6][2],col))]
SW=mat([41310,39780,37230],-4)+mat([162,156,146],-2)+mat([48195,46410,43350],-4);CU=mat([179,176,168],0);RD=mat([22950,18870,12240],-4)+[k+1 for k,l in enumerate(M.L) if l[3] in(-8,-6)]+mat([20400,20910,21930],-4);TE=[k+1 for k,l in enumerate(M.L) if l[4]=='TERÉN']
C=np.full(65536,6,'u1');C[SW]=2;C[CU]=3;C[RD]=1;C[TE]=9
Z='/home/user/Claud/zlin3d/';A=np.array(Image.open(Z+'zlin_povrch.png'));B=np.array(Image.open(Z+'zlin_zapad_povrch.png'))
def f(t):
    a,b=t;x,z=np.meshgrid(a*250+np.arange(250)+.5,b*250+np.arange(250)+.5);x=x.ravel();z=z.ravel();c=C[M.body(x,z)]
    r=np.clip((z+6800)//2,0,4999).astype(int);s=np.where(x>=-3500,A[r,np.clip((x+3500)//2,0,3749).astype(int)],B[r,np.clip((x+7250)//2,0,1874).astype(int)])
    return np.where(c==9,np.where(np.isin(s,(1,2,3,11)),4,5),c).reshape(250,250).astype('u1')
if __name__=='__main__':
    I=np.load('dl4_i.npy');o=np.lexsort((I[:,0],I[:,1]))
    with Pool(4) as p:r=p.map(f,[tuple(I[k]) for k in o],chunksize=30)
    m=np.zeros((len(I),250,250),'u1')
    for k,x in zip(o,r):m[k]=x
    np.save('dlm.npy',m);print(np.bincount(m.ravel())/m.size)
