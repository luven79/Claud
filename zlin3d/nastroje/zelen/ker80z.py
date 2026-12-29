"""ker80z.py – přidá stromy z ke2/ do zlin_kere.png (za dosavadní stromy, před keře); vždy vychází z ker79_pred.png"""
import json,glob,os,shutil,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
F='/home/user/Claud/zlin3d/zlin_kere.png';P='ker79_pred.png'
if not os.path.exists(P):shutil.copy(F,P)
im=Image.open(P).convert('RGB');W=im.size[0];raw=np.array(im).reshape(-1);r=raw[:len(raw)//6*6].reshape(-1,6);nt=int(r[0,0])<<16|int(r[0,1])<<8|int(r[0,2]);nb=int(r[0,3])<<16|int(r[0,4])<<8|int(r[0,5])
A=[];C=[]
for f in sorted(glob.glob('ke2/*.json')):
    for q in json.load(open(f)):A.append(q[:4]);C.append(sum(q[4])/3)
A=np.array(A);C=np.array(C);k=(A[:,2]<38);A,C=A[k],C[k];s=r[1:nt+1].astype(int);T=cKDTree(np.c_[(s[:,0]*256+s[:,1])/4-7260,(s[:,2]*256+s[:,3])/4-6800]);d,_=T.query(A[:,:2]);k=d>2.2;A,C=A[k],C[k]
ton=np.clip(np.argsort(np.argsort(C))*13//len(C)+1,0,15);X=np.round((A[:,0]+7260)*4).astype(int);Z=np.round((A[:,1]+6800)*4).astype(int);R=np.clip(np.round((A[:,3]-1)/.45),0,15).astype(int);H=np.clip(np.round(A[:,2]*5),0,255).astype(int)
N=np.c_[X>>8,X&255,Z>>8,Z&255,R<<4|ton,H].astype('u1');n=nt+len(N);h=np.array([[n>>16,n>>8&255,n&255,nb>>16,nb>>8&255,nb&255]],'u1');o=np.vstack([h,r[1:nt+1],N,r[nt+1:nt+1+nb]]).reshape(-1);rows=int(np.ceil(len(o)/3/W));b=np.zeros(rows*W*3,'u1');b[:len(o)]=o;Image.fromarray(b.reshape(rows,W,3)).save(F,optimize=True);print(nt,'+',len(N),'keřů',nb,os.path.getsize(F))
