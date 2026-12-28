# hladká vozovka třídy T. Bati (západ) podle laseru: podélný profil + příčný sklon přes celou skutečnou šířku; vstup ze zálohy r75
import json,numpy as np,cv2
from scipy import ndimage as nd
from tw1 import *
G=np.load('t5/G0.npy',mmap_mode='r').astype('f8');lz=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest')
F=np.load('zaloha76/t5/F.npy');X0,Z0=-7260,-6800;M=np.zeros(F.shape,'i1')
from scipy.spatial import cKDTree
from matplotlib.path import Path
med=lambda v,n:nd.median_filter(v,n,mode='nearest')
def okraje(A,s,polys,lo=-30,hi=30,o0=0):   # rozsah vozovky napříč podle nakreslených ploch
    o=np.arange(lo,hi,.25);S,O=np.meshgrid(s,o,indexing='ij');x,z=A.bod(S.ravel(),O.ravel());m=np.zeros(len(x),bool)
    for r in polys:m|=Path(np.array(r).reshape(-1,2)).contains_points(np.c_[x,z])
    m=m.reshape(S.shape);a=np.full(len(s),np.nan);b=a.copy()
    for k in range(len(s)):
        q=np.flatnonzero(m[k])
        if len(q)>8:a[k],b[k]=o[q[0]],o[q[-1]]
    return a,b
def pas(A,s,se,ne,s0,s1,first):
    global F
    a=np.zeros(len(s));b=np.zeros(len(s));R=[]
    ob=lambda k:np.linspace(se[k]+.8,ne[k]-.8,16)
    for k in range(len(s)):
        o=ob(k);x,z=A.bod(np.full(16,s[k]),o);y=lz(x,z);w=np.ones(16)
        for _ in range(5):
            B=np.c_[np.ones(16),o];c=np.linalg.lstsq(B*w[:,None],y*w,rcond=None)[0];r=y-B@c;w=1/(1+(r/.06)**2)
        b[k]=c[1]
    b=nd.gaussian_filter1d(np.clip(med(b,15),-.025,.025),10,mode='nearest')
    for k in range(len(s)):o=ob(k);x,z=A.bod(np.full(16,s[k]),o);a[k]=np.median(lz(x,z)-b[k]*o)
    a=nd.gaussian_filter1d(med(a,9),6,mode='nearest')
    for k in range(0,len(s),5):o=ob(k);x,z=A.bod(np.full(16,s[k]),o);R.append(np.c_[np.full(16,s[k]),o,lz(x,z)-a[k]-b[k]*o])
    R=np.vstack(R);print('odchylka od laseru p50/90/99',np.percentile(abs(R[:,2]),[50,90,99]).round(3),'místa >.2',sorted({int(q//20*20) for q in R[abs(R[:,2])>.2][:,0]}))
    xs,zs=A.bod(s,0*s);x0,x1,z0,z1=int(xs.min())-45,int(xs.max())+45,int(zs.min())-45,int(zs.max())+45
    gx,gz=np.meshgrid(np.arange(x0,x1)+.5,np.arange(z0,z1)+.5);S2=np.arange(s[0],s[-1]+.01,.25);px,pz=A.bod(S2,0*S2);d,n=cKDTree(np.c_[px,pz]).query(np.c_[gx.ravel(),gz.ravel()],distance_upper_bound=42);n=np.minimum(n,len(S2)-1)
    sg=S2[n];ex,ez=A.bod(S2,0*S2+1.);nx,nz=(ex-px)[n],(ez-pz)[n];og=(gx.ravel()-px[n])*nx+(gz.ravel()-pz[n])*nz;ok=np.isfinite(d)&(sg>s0)&(sg<s1)
    e=np.maximum(og-np.interp(sg,s,ne),np.interp(sg,s,se)-og);end=np.minimum(sg-s0,s1-sg)/12
    T=np.interp(sg,s,a)+np.interp(sg,s,b)*og;w=np.clip((3.6-e)/2.8,0,1)*np.clip(end,0,1);w[~ok]=0;w=w*w*(3-2*w)
    i=(gx.ravel()-X0).astype(int);j=(gz.ravel()-Z0).astype(int);f=F[j,i].astype('f8');pr=M[j,i]
    core=ok&(e<.8)&(end>=1)
    if first:ring=(w>0)&~core&~np.isnan(f)&(abs(T-f)<.5)
    else:   # druhá ulice: kde už leží první, plynulý přechod
        core&=pr!=2;ring=(w>0)&~core&(pr!=2)&~np.isnan(f)&(abs(T-f)<.5)
        dd=nd.distance_transform_edt(M!=2)[j,i];wt=np.clip(dd/6,0,1);c2=core&(dd<6);T=np.where(c2,T*wt+PRV[j,i]*(1-wt),T)
    print('jádro',core.sum(),'okraj',ring.sum(),'změna p50/90/max',np.nanpercentile(abs(T-f)[core],[50,90,100]).round(3))
    F[j[core],i[core]]=T[core];F[j[ring],i[ring]]=(T*w+f*(1-w))[ring];M[j[ring],i[ring]]=1;M[j[core],i[core]]=2
    if first:   # první plocha protažená do okolí
        I=nd.distance_transform_edt(M!=2,return_distances=False,return_indices=True) if 0 else None
        g=np.zeros(F.shape,'f4');g[j[ok],i[ok]]=T[ok];return g
src=open('tb8.py').read()
import re
def tab(n):
    m=re.search(r'^%s=(\[.*?\])\s*(?:;|$)'%n,src,re.M|re.S);return eval(m.group(1))
s=np.arange(0.,1656);ne=np.interp(s,*np.array(tab('NE'),float).T);se=np.interp(s,*np.array(tab('SE'),float).T)
PRV=pas(W,s,se,ne,22,1654,True)
AV=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av'];P=[]
ss=np.arange(0.,240);x,z=ST.bod(np.arange(10,120,4.),np.full(28,5.))
for k,(c,r) in enumerate(AV):
    if Path(np.array(r).reshape(-1,2)).contains_points(np.c_[x,z]).sum()>6:P.append(r);print('Štefánikova av',k,len(r)//2)
lo,hi=okraje(ST,ss,P);g=~np.isnan(lo);print('ST rozsah',ss[g].min(),ss[g].max());lo,hi=np.interp(ss,ss[g],lo[g]),np.interp(ss,ss[g],hi[g]);print(np.c_[ss,lo,hi][::12].round(1).tolist())
pas(ST,ss,med(lo,7),med(hi,7),14,min(ss[g].max()-1,236),False)
core=M==2;np.save('t5/F.npy',F);np.save('t5/tbM.npy',M)
q=np.load('zaloha76/pas2.npz');p={k:q[k] for k in q.files};n0=int(p['n0']);X,Z=p['X'],p['Z'];print({k:p[k].shape for k in p},'V',np.unique(p['V'][:n0])[:12],'KA',np.unique(p['KA']))
ci=np.clip((X-X0).astype(int),0,F.shape[1]-1);cj=np.clip((Z-Z0).astype(int),0,F.shape[0]-1);m=M[cj,ci]
nr=m==1;p['Y']=p['Y'].astype('f8');p['Y'][nr]=F[cj,ci][nr];ke=m!=2;k0=ke[:n0]
jj,ii=np.nonzero(core);N=len(jj);xn,zn,yn=ii+X0+.5,jj+Z0+.5,F[jj,ii].astype('f8')
for c,v in(('KA',0),('UA',1),('K2',0)):p[c]=np.r_[p[c][k0],np.full(N,v,p[c].dtype)]
new=dict(X=xn,Z=zn,Y=yn,V=np.full(N,80.))
for c in'XZYV':p[c]=np.r_[p[c][:n0][k0],new[c],p[c][n0:][ke[n0:]]]
p['n0']=np.array(k0.sum()+N);np.savez('pas2.npz',**p);print('bodů',len(p['X']),'odebráno',(~ke).sum(),'přidáno',N,'upraveno',nr.sum())
