"""plzs.py [zapis] – výběr živých plotů z plz/*.json: jen u domů, ne v lese a v porostu, ne tam, kde už plot je → klíč zp v zlin_zahrady.json; keře (k) stojící v plotu se vyřadí"""
import json,glob,numpy as np,sys,cv2
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from hra78 import dsm,dmr
Z='/home/user/Claud/zlin3d/';J=json.load(open(Z+'zlin_zahrady.json'))
A=[l for f in glob.glob('plz/*.json') for l in json.load(open(f))]
B=np.load('hrB.npy')>0;db=nd.distance_transform_edt(~B)*2
def hus(l,s=1.):
    P=np.array(l,float).reshape(-1,2)/10;o=[]
    for a,b in zip(P[:-1],P[1:]):
        n=max(1,int(np.hypot(*(b-a))/s));o.append(a+(b-a)*(np.arange(n)[:,None]/n))
    return np.vstack(o+[P[-1:]]) if o else P
old=[hus(q[2:]) for q in J['p'] if q[0]%10==1 and len(q)>5];T=cKDTree(np.vstack(old))
D=[hus(l[1:]) for l in A];L=np.array([len(d) for d in D]);N=np.repeat(np.arange(len(D)),L);P=np.vstack(D)
d=db[np.clip(((P[:,1]+6800)/2).astype(int),0,4999),np.clip(((P[:,0]+7250)/2).astype(int),0,5624)]
dm=np.bincount(N,d)/L;ex=np.bincount(N,T.query(P)[0]<1.6)/L
an=np.arange(12)*np.pi/6;hi=np.zeros(len(P));vh=np.zeros(len(P));q=0
bz=lambda x,z:B[np.clip(((z+6800)/2).astype(int),0,4999),np.clip(((x+7250)/2).astype(int),0,5624)]
for r in(4,7,11):
    for t in an:
        x,z=P[:,0]+r*np.cos(t),P[:,1]+r*np.sin(t);h=dsm(x-.75,z+.35)-dmr(x-.75,z+.35);b=bz(x,z);hi+=(h>4)&~b;vh+=(h>1.3)&~b;q+=1
hi=np.bincount(N,hi/q)/L;vh=np.bincount(N,vh/q)/L
# hranice parcel do 1,1 m (rastr 0,5 m)
HR=np.zeros((20000,22500),'u1')
for f in glob.glob('parc/*.json'):
    for _,d_,v_,g in json.load(open(f)):cv2.polylines(HR,[np.round((np.array(r_).reshape(-1,2)+[7250,6800])*2*8).astype(np.int32) for r_ in g if len(r_)>5],True,1,4,shift=3)
hr=np.bincount(N,HR[np.clip(((P[:,1]+6800)*2).astype(int),0,19999),np.clip(((P[:,0]+7250)*2).astype(int),0,22499)])/L;del HR
# hřbítek po metru: výška (největší z ±1 m napříč) a převýšení proti bokům
di=np.gradient(P,axis=0);di/=np.hypot(*di.T)[:,None]+1e-6;no=np.c_[-di[:,1],di[:,0]]
hh=lambda o:np.nan_to_num(dsm(P[:,0]+no[:,0]*o-.75,P[:,1]+no[:,1]*o+.35)-dmr(P[:,0]+no[:,0]*o-.75,P[:,1]+no[:,1]*o+.35),nan=9)
c=np.maximum.reduce([hh(-.8),hh(0),hh(.8)]);pr=c-np.maximum(np.minimum(hh(-2.4),hh(-3.2)),np.minimum(hh(2.4),hh(3.2)))
cv=np.zeros(len(D));p2=np.zeros(len(D));ro=np.zeros(len(D));i0=np.r_[0,np.cumsum(L)]
for k in range(len(D)):
    a=c[i0[k]:i0[k+1]];cv[k]=a.std()/max(a.mean(),.3);p2[k]=np.percentile(pr[i0[k]:i0[k+1]],20);X=D[k]-D[k].mean(0);ro[k]=np.linalg.svd(X,compute_uv=False)[1]/np.sqrt(len(X))/max(len(X),1)
hv=np.array([l[0] for l in A])/10
np.savez('plzf.npz',dm=dm,ex=ex,hi=hi,vh=vh,L=L,hr=hr,cv=cv,p2=p2,ro=ro,hv=hv)
# podél nakreslené cesty nebo pěšiny (0,6–2,6 m od okraje)
R_=np.load('sv/u77/trida3.npy',mmap_mode='r');po=np.zeros(len(P),bool)
for o in(-2.6,-1.8,-1.1,1.1,1.8,2.6):
    x=P[:,0]+no[:,0]*o;z=P[:,1]+no[:,1]*o;po|=R_[np.clip(((z+6800)/.4).astype(int),0,R_.shape[0]-1),np.clip(((x+7260)/.4).astype(int),0,R_.shape[1]-1)]>0
po=np.bincount(N,po)/L
dobr=(p2>.35)&(((hr>.6)&(cv<.3)&(ro<.065))|((hr>.35)&(cv<.22)&(ro<.05))|((po>.7)&(cv<.25)&(ro<.06))|((cv<.17)&(ro<.033)&(L>8)&(vh<.33)))
ok=dobr&(dm<30)&(ex<.4)&(hi<.16)&(vh<.42)&(L>7)
print('nalezeno',len(A),L.sum(),'m; u domů',(dm<30).sum(),'; ne porost',((dm<30)&(hi<.16)&(vh<.42)).sum(),'; bere se',ok.sum(),L[ok].sum(),'m; už bylo',(ex>=.4).sum())
np.save('plzok.npy',ok);json.dump([A[k] for k in np.flatnonzero(ok)],open('zp.json','w'),separators=(',',':'))
if 'zapis' in sys.argv:
    J['zp']=json.load(open('zp.json'));K=np.array(J['k']).reshape(-1,3);t=cKDTree(np.vstack([D[k] for k in np.flatnonzero(ok)]));m=t.query(K[:,:2]/10)[0]>1.1;print('keřů v plotech',(~m).sum());J['k']=K[m].ravel().tolist()
    json.dump(J,open(Z+'zlin_zahrady.json','w'),separators=(',',':'))
