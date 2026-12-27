"""Úzké proužky trávy (<=1,2 m) mezi zpevněnými plochami: kde povrchová mapa opravdu kreslí trávu a co je na ortofotu. python3 pasky.py sv/p cst.txt"""
import sys;src=open('rez.py').read().split('S=[]')[0];exec(src)
from PIL import Image
A=np.asarray(Image.open('/home/user/Claud/zlin3d/zlin_povrch.png'));B=np.asarray(Image.open('/home/user/Claud/zlin3d/zlin_zapad_povrch.png'))
def pov(x,z):
    r=np.clip(((z+6800)/2).astype(int),0,4999);return np.where(x>=-3500,A[r,np.clip(((x+3500)/2).astype(int),0,3749)],B[r,np.clip(((x+7250)/2).astype(int),0,1874)])
S=[]
for q,r in zip(Q,R):
    e=np.flatnonzero(np.diff(r))+1;a=np.r_[0,e];b=np.r_[e,len(r)];t=r[a];n=(b-a)*.2;x=a*.2;st=next((k for k in range(len(t)) if t[k]==5 and n[k]>1 and x[k]>q[4]),len(t))
    for k in range(1,min(len(t)-1,st)):
        if t[k]==4 and .3<=n[k]<=1.3 and t[k-1] in(1,2,3) and t[k+1] in(1,2,3) and x[k]<q[4]+8:
            m=x[k]+n[k]/2;S.append((q[0]+q[2]*m,q[1]+q[3]*m,n[k],q[5],t[k-1]*10+t[k+1],q[2],q[3]))
S=np.array(S);p=pov(S[:,0],S[:,1]);g=(p>=4)&(p<=10);print('proužků',len(S)*2,'m, z toho tráva',g.sum()*2,'m; šířka',np.percentile(S[g,2],[10,50,90]).round(2));S=np.c_[S,p];np.save('pasky.npy',S)
import collections;print(collections.Counter(S[g,4].astype(int)))
