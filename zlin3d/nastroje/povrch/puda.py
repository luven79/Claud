# puda.py : barva každé buňky povrchu (2 m) z ortofota 12,5 cm -> t5/barva_{m,z}.npz (průměr RGB, rozptyl jasu)
import numpy as np,os,sys
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
from concurrent.futures import ProcessPoolExecutor
def tile(a):
    q=[]
    for f in a:
        i,j=map(int,f[:-4].split('_'));im=Image.open('hi/'+f).convert('RGB').resize((1000,1000),Image.BOX);t=np.asarray(im,'f4').reshape(125,8,125,8,3)
        l=t.mean(4);q.append((i,j,t.mean((1,3)).astype('u1'),l.std((1,3)).astype('u1')))
    return q
if __name__=='__main__':
    fs=sorted(os.listdir('hi'));B={}
    for n,x0,w in(('m',-3500,3750),('z',-7250,1875)):B[n]=[x0,np.zeros((5000,w,3),'u1'),np.zeros((5000,w),'u1')]
    with ProcessPoolExecutor(4) as e:
        for q in e.map(tile,[fs[k::12] for k in range(12)]):
            for i,j,c,s in q:
                for n in 'mz':
                    x0,A,S=B[n];X=int((i*250-x0)/2);Z=int((j*250+6800)/2);x1=max(0,X);z1=max(0,Z);x2=min(A.shape[1],X+125);z2=min(5000,Z+125)
                    if x2>x1 and z2>z1:A[z1:z2,x1:x2]=c[z1-Z:z2-Z,x1-X:x2-X];S[z1:z2,x1:x2]=s[z1-Z:z2-Z,x1-X:x2-X]
    for n in 'mz':np.savez(f't5/barva_{n}.npz',c=B[n][1],s=B[n][2])
