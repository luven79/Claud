# oprava os chodníků podle ortofota 12,5 cm: úsek v trávě se posune na dlažbu do 4 m, a když tam žádná není, smaže se
import json,math,numpy as np,os,sys
from PIL import Image,ImageFile
from concurrent.futures import ThreadPoolExecutor
from shapely.geometry import LineString,Point
from shapely import STRtree,points,distance,prepare
ImageFile.LOAD_TRUNCATED_IMAGES=True
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];BP=ns['B'];G0=np.load('t5/G0.npy')
P=json.loads(json.loads(open(sys.argv[1] if len(sys.argv)>1 else 'cst.txt').read()[5:]))
RC=('primary','secondary','tertiary','residential','service','unclassified','track','motorway','trunk')
RL=[(LineString(np.array(p[4]).reshape(-1,2)),(p[2] or 5)/2,p[0]) for p in P if p[1] in RC and len(p[4])>=4];TR=STRtree([r[0] for r in RL])
FL=[(LineString(np.array(p[4]).reshape(-1,2)),p[0]) for p in P if p[1] in('footway','path','pedestrian','cycleway','steps') and len(p[4])>=4 and np.ptp(np.array(p[4]).reshape(-1,2),0).max()>.5];TF=STRtree([f[0] for f in FL])
TB=STRtree(BP)
OF=np.round(np.arange(-4.8,4.81,.4),1);N0=len(OF)//2;H2=2   # pás ±0,8 m
Q=[];I=[]
for i,c,n,w,l,zv,br in P:
    if c!='footway' or br:continue
    p=np.array(l).reshape(-1,2);s=0
    for a,b in zip(p,p[1:]):
        L=np.hypot(*(b-a))
        if L<.05:s+=L;continue
        u=(b-a)/L
        for d in np.arange((.5-s)%1.,L,1.):q=a+u*d;Q.append((q[0],q[1],-u[1],u[0]));I.append((i,s+d))
        s+=L
Q=np.array(Q);I=np.array(I);X=Q[:,0,None]+Q[:,2,None]*OF;Z=Q[:,1,None]+Q[:,3,None]*OF
C=np.full(X.shape+(3,),np.nan,'f4');T=np.floor(X/250).astype(int)*10000+np.floor(Z/250).astype(int)
def tl(t):
    b=(t+5000)%10000-5000;a=(t-b)//10000;f=f'hi/{a}_{b}.jpg'
    if not os.path.exists(f):return
    im=np.asarray(Image.open(f).convert('RGB').reduce(2),'f4');k=im.shape[0]/250;kx=im.shape[1]/250;m=T==t
    C[m]=im[np.clip(((Z[m]-b*250)*k).astype(int),0,im.shape[0]-1),np.clip(((X[m]-a*250)*kx).astype(int),0,im.shape[1]-1)]
with ThreadPoolExecutor(4) as e:list(e.map(tl,np.unique(T)))
R,G,B=C[...,0],C[...,1],C[...,2];lum=(R+G+B)/3;ex=(2*G-R-B)/(R+G+B+1)
def g0(x,z):return G0[np.clip(((z+6800)/2).astype(int),0,G0.shape[0]-1),np.clip(((x+7250)/2).astype(int),0,G0.shape[1]-1)]
up=np.stack([np.asarray(dsm(X[:,k],Z[:,k]))-g0(X[:,k],Z[:,k]) for k in range(0,len(OF),2)],1);up=np.repeat(up,2,1)[:,:len(OF)]
ok=np.isfinite(lum)&(lum>38)&(up<1.0);gr=ok&(ex>.05);pv=ok&(ex<.035)
# místní kontrast: dlažba je světlejší a méně zelená než okolí ±5 m napříč a ±6 m podél
from scipy.ndimage import uniform_filter1d
PT=points(X.ravel(),Z.ravel());veh=np.zeros(X.size,bool)
a,b=TR.query(PT,predicate='dwithin',distance=9);hw=np.array([r[1] for r in RL]);gm=np.array([r[0] for r in RL]);dd=distance(PT[a],gm[b]);np.logical_or.at(veh,a,dd<hw[b]+.35)
a,b=TB.query(PT,predicate='intersects');veh[a]=True;veh=veh.reshape(X.shape)
gx=np.where(ok&~veh,ex,np.nan);gl=np.where(ok&~veh,lum,np.nan)
import warnings;warnings.simplefilter('ignore')
eg=np.nanpercentile(gx,70,axis=1);lg=np.nanpercentile(gl,40,axis=1);eg=np.where(np.isfinite(eg),eg,.08);lg=np.where(np.isfinite(lg),lg,80)
v=.6*np.clip((eg[:,None]-ex)/.035-.6,-1,1)+.6*np.clip((lum/lg[:,None]-1)/.22-.5,-1,1);v=np.where(ok,v,-.15)
cs=np.cumsum(np.pad(v,((0,0),(2,1)),mode='edge'),1);band=(cs[:,3:]-cs[:,:-3])/3
band=band[:,:len(OF)]
band[veh]=-1.2
cur=band[:,N0].copy();c0=gr[:,N0-1:N0+2].mean(1)>.6;k0=ok[:,N0]
def run(f):
    e=np.flatnonzero(np.diff(np.r_[0,f.astype(int),0]));return list(zip(e[::2],e[1::2]))
OUT=[];nS=nD=nV=0;lS=lD=lV=0
for i in np.unique(I[:,0]):
    m=np.flatnonzero(I[:,0]==i);n=len(m)
    if n<6:continue
    a=(c0&k0)[m].astype(float);kk=k0[m].astype(float);w=np.ones(min(9,n));sg=np.convolve(a,w,'same')[:n];sk=np.convolve(kk,w,'same')[:n]
    f=(sk>=4)&(sg/np.maximum(sk,1)>=.75);rs=[r for r in run(f) if r[1]-r[0]>=8]
    if not rs:continue
    # nejlepší posun po délce: dlažba, plynulost, malá vzdálenost
    S=uniform_filter1d(band[m],3,axis=0)-.03*np.abs(OF);D=S[0].copy();bk=np.zeros((n,len(OF)),int);pen=.55*np.abs(OF[:,None]-OF[None])/.4
    for q in range(1,n):
        t=D[None]-pen;b=t.argmax(1);bk[q]=b;D=t[np.arange(len(OF)),b]+S[q]
    o=np.zeros(n,int);o[-1]=D.argmax()
    for q in range(n-1,0,-1):o[q-1]=bk[q,o[q]]
    st=np.zeros(n,int);off=np.zeros(n)
    for r0,r1 in rs:
        sl=slice(r0,r1);oo=o[sl];mm=m[sl];z=k0[mm]
        bb=band[mm,oo];lev=np.array([gr[x,max(0,y-6):max(1,y-2)].mean() for x,y in zip(mm,oo)]);pra=np.array([gr[x,y+3:y+7].mean() if y+3<len(OF) else 0 for x,y in zip(mm,oo)])
        if (bb>.15).mean()>.65 and bb.mean()>.3:st[sl]=1;off[sl]=OF[oo]
        else:st[sl]=2
    dl=(st==2).sum();ev=k0[m].sum()
    all_=dl>=.5*max(ev,1) and dl>=.4*n
    if all_:st[:]=2
    else:
        # zbytky do 7 m mezi smazanými úseky nebo na konci
        for r0,r1 in run(st!=2):
            if r1-r0<7 and (st==2).any() and not(r0==0 and r1==n):st[r0:r1]=2
    # náběh posunu
    if (st==1).any():
        t=np.where(st==1,off,np.nan);ix=np.flatnonzero(st==1);dst=np.abs(np.arange(n)[:,None]-ix).min(1);nr=ix[np.abs(np.arange(n)[:,None]-ix).argmin(1)];off=np.where(st==1,off,off[nr]*np.clip(1-dst/6,0,1));off=np.convolve(np.pad(off,2,mode='edge'),np.ones(5)/5,'valid')
    OUT.append((int(i),m,st,off,all_));nS+=(st==1).any();nD+=(st==2).any();lS+=(st==1).sum();lD+=(st==2).sum()
print(len(OUT),'chodníků; posun',nS,lS,'m; smazat',nD,lD,'m; celé',sum(o[4] for o in OUT))
def dp(P0,eps=.12):
    return np.array(LineString(P0).simplify(eps).coords) if len(P0)>2 else np.array(P0)
RES=[];VIEW=[]
for i,m,st,off,al in OUT:
    p=next(q for q in P if q[0]==i);l=np.array(p[4]).reshape(-1,2);seg=[]
    if not al:
        for r0,r1 in run(st!=2):
            pts=np.c_[Q[m,0]+Q[m,2]*off,Q[m,1]+Q[m,3]*off][r0:r1]
            if r0==0:pts=np.vstack([l[0]+Q[m[0],2:4]*off[0],pts])
            if r1==len(m):pts=np.vstack([pts,l[-1]+Q[m[-1],2:4]*off[-1]])
            if len(pts)<3:continue
            seg.append(np.round(dp(pts),2).ravel().tolist())
    RES.append([i,round(l[0][0],2),round(l[0][1],2),len(p[4]),seg])
    for r0,r1 in run(st==1)+run(st==2):
        VIEW.append((int(r1-r0),i,*[round(float(x)) for x in Q[m[(r0+r1)//2],:2]],float(I[m[r0],1]),float(I[m[r1-1],1]),'posun' if st[r0]==1 else ('cely' if al else 'smazat'),round(float(np.median(off[r0:r1])),1)))
VIEW.sort(key=lambda t:(t[6],-t[0]));json.dump(RES,open('chodos.json','w'),separators=(',',':'));json.dump(VIEW,open('chodos_v.json','w'))
np.savez('chodos.npz',Q=np.c_[Q],I=I);np.save('chodos_off.npy',np.concatenate([np.c_[m,st,off] for i,m,st,off,al in OUT]))
from collections import Counter
print(Counter(v[6] for v in VIEW),os.path.getsize('chodos.json'))
