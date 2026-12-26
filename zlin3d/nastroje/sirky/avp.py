"""Rozšířená vozovka (klíč av) do výpočtu terénu: výška navazuje na okraj ulice, napříč podle laseru nejvýš 2,5 %. Spouští se mezi smir.py a teren5.py; s parametrem 'jen' jen vypíše nesedící plochy."""
import json,numpy as np,sys
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import cv2
def vn(r,x,z):
    a=r.min(0)-2;w,h=np.ceil((r.max(0)+2-a)*10).astype(int);M=np.zeros((h,w),'u1');cv2.fillPoly(M,[np.round((r-a)*10).astype('i4')],1);M=cv2.dilate(M,np.ones((3,3),'u1'));return M[np.clip(((z-a[1])*10).astype(int),0,h-1),np.clip(((x-a[0])*10).astype(int),0,w-1)]>0
S='/tmp/claude-0/s/296628641854/scratchpad/';AV=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av']
p={k:v for k,v in np.load(S+'pas.npz').items()}
if 'av' in p:n=int(p.pop('av'));p={k:v[:n] for k,v in p.items()}   # opakované spuštění
n0=len(p['X']);G=np.load(S+'t5/Gz.npy');smp=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest')
u=np.flatnonzero((p['K']==2)|(p['K']==4));t=cKDTree(np.c_[p['X'][u],p['Z'][u]]);X=[];Z=[];Y=[];V=[];I=[];bad=[]
for q,(c,r) in enumerate(AV):
    r=np.array(r,float).reshape(-1,2);a,b=r.min(0);e,f=r.max(0);x,z=np.meshgrid(np.arange(a,e+.7,.7),np.arange(b,f+.7,.7));m=vn(r,x.ravel(),z.ravel());x,z=x.ravel()[m],z.ravel()[m]
    if not len(x):continue
    d,i=t.query(np.c_[x,z],k=4);w=1/(d+.3)**2;ye=(p['Y'][u][i]*w).sum(1)/w.sum(1);d=d[:,0];l=smp(x,z);D=l-ye;h=np.median(abs(D));hh=np.percentile(abs(D),90)
    if hh>.45 or d.max()>14:bad.append((q,round(float(h),2),round(float(hh),2),round(float(d.max()),1),int(x.mean()),int(z.mean()),int(len(x)*.49)))
    if h>1.2 or np.median(d)>9:continue
    y=ye+np.clip(D,-.025*d-.02,.025*d+.02);tt=cKDTree(np.c_[x,z]);nb=tt.query_ball_point(np.c_[x,z],2.2);y=np.array([y[k].mean() for k in nb])*.7+y*.3
    X.append(x);Z.append(z);Y.append(y);V.append(np.full(len(x),30.));I.append(np.full(len(x),p['I'].max()+1+q))
bad.sort(key=lambda b:-b[2]);print('nesedících ploch',len(bad));[print(*b) for b in bad[:45]]
json.dump(bad,open(S+'avbad.json','w'))
if 'jen' not in sys.argv:
    X,Z,Y,V,I=map(np.concatenate,(X,Z,Y,V,I));T=np.load(S+'pasT.npy');gi=np.clip(((Z+6800)/2).astype(int),0,T.shape[0]-1);gj=np.clip(((X+7250)/2).astype(int),0,T.shape[1]-1);k=np.isnan(T[gi,gj]);T[gi[k],gj[k]]=Y[k];np.save(S+'pasT.npy',T)
    for k,v in dict(X=X,Z=Z,Y=Y,V=V,K=np.full(len(X),2),I=I,N=np.zeros(len(X)),A=np.arange(len(X))*.7).items():p[k]=np.r_[p[k],v]
    np.savez(S+'pas.npz',av=np.array(n0),**p)
print('bodů rozšířené vozovky',sum(map(len,X)) if isinstance(X,list) else len(X))
