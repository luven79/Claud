"""Podélné stání u kraje vozovky: auta z ortofota zčásti mimo nakreslenou vozovku + zpevněný povrch na podrobném ortofotu → pruh asfaltu s obrubníkem až za ním (SIR.pp). python3 pruhy.py [zapis]"""
import json,sys,math,numpy as np,functools
from PIL import Image,ImageFile
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
ImageFile.LOAD_TRUNCATED_IMAGES=True
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
RD=json.loads(json.loads(open(S+'cst.txt').read()[5:]));CL=('primary','secondary','tertiary','residential','unclassified')
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);T=np.load(S+'autr.npy')
TR=np.load(S+'sv/g/trida3.npy',mmap_mode='r');tr=lambda x,z:TR[np.clip(((z+6800)/.4).astype(int),0,TR.shape[0]-1),np.clip(((x+7260)/.4).astype(int),0,TR.shape[1]-1)]
@functools.lru_cache(40)
def tile(a,b):
    try:return np.asarray(Image.open(f'{S}hi/{a}_{b}.jpg').convert('RGB').resize((2000,2000))).astype('f4')
    except Exception:return None
def zelen(x,z):
    r=np.full(len(x),np.nan);a=np.floor(x/250).astype(int);b=np.floor(z/250).astype(int)
    for q in set(zip(a.tolist(),b.tolist())):
        t=tile(*q);m=(a==q[0])&(b==q[1])
        if t is None:continue
        k=t.shape[0]/250;p=t[np.clip(((z[m]-q[1]*250)*k).astype(int),0,t.shape[0]-1),np.clip(((x[m]-q[0]*250)*k).astype(int),0,t.shape[1]-1)];r[m]=(2*p[:,1]-p[:,0]-p[:,2])/(p.sum(1)+1)
    return r
# úseky ulic
G=[];gi=[]
for n,r in enumerate(RD):
    if r[1] not in CL or r[6]:continue
    l=np.array(r[4],float).reshape(-1,2);w=r[2] or 6;s=0
    for a,b in zip(l,l[1:]):
        L=np.hypot(*(b-a))
        if L>.05:G.append((n,a[0],a[1],(b[0]-a[0])/L,(b[1]-a[1])/L,L,s,w/2));s+=L
G=np.array(G);mid=[];mi=[]
for k,g in enumerate(G):
    for t in np.arange(0,g[5]+3,3):mid.append((g[1]+g[3]*min(t,g[5]),g[2]+g[4]*min(t,g[5])));mi.append(k)
tk=cKDTree(mid);mi=np.array(mi);co=[];pc=Counter()
cx,cz,ct=A[:,0]/10,A[:,1]/10,np.radians(A[:,2]);cc,cs=np.cos(ct),np.sin(ct);tc=cKDTree(np.c_[cx,cz])
U=np.array([(u,v) for u in(-2.1,-.7,.7,2.1) for v in(-.85,.85)])
for i in range(len(cx)):
    best=None
    for j in set(mi[tk.query_ball_point((cx[i],cz[i]),11)].tolist()):
        g=G[j];dx,dz=cx[i]-g[1],cz[i]-g[2];t=dx*g[3]+dz*g[4]
        if t<-1 or t>g[5]+1:continue
        d=-dx*g[4]+dz*g[3];q=abs(d)-g[7]
        if best is None or q<best[0]:best=(q,j,d)
    if best is None:continue
    g=G[best[1]];X=cx[i]+cc[i]*U[:,0]-cs[i]*U[:,1];Y=cz[i]+cs[i]*U[:,0]+cc[i]*U[:,1];d=(-(X-g[1])*g[4]+(Y-g[2])*g[3])*np.sign(best[2]);t=(X-g[1])*g[3]+(Y-g[2])*g[4]
    if d.min()>g[7]+.9 or d.max()<g[7]+.35 or d.max()>g[7]+6:continue
    c=tr(X,Y);pc['u kraje']+=1
    if (c>0).all():pc['celé na ploše']+=1;continue
    if (c==3).sum()>=4:pc['na parkovišti']+=1;continue
    if (c==1).sum()>=4:pc['na chodníku nebo dlažbě']+=1;continue
    out=d.max()+.3;s0,s1=t.min()-.6,t.max()+.6
    # povrch mezi krajem vozovky a vnější stranou auta, mimo auta
    a,b=np.meshgrid(np.arange(s0-1,s1+1,.25),np.arange(g[7]+.3,out,.25));a,b=a.ravel(),b.ravel()*np.sign(best[2]);PX=g[1]+g[3]*a-g[4]*b;PZ=g[2]+g[4]*a+g[3]*b;ok=np.ones(len(a),bool)
    for q in tc.query_ball_point((cx[i],cz[i]),9):u=(PX-cx[q])*cc[q]+(PZ-cz[q])*cs[q];v=-(PX-cx[q])*cs[q]+(PZ-cz[q])*cc[q];ok&=~((abs(u)<2.5)&(abs(v)<1.15))
    e=zelen(PX[ok],PZ[ok]);e=e[np.isfinite(e)];gr=(e>.055).mean() if len(e)>12 else 0
    if gr>.35:pc['na trávě i podle ortofota']+=1;continue
    pc['zpevněno']+=1;co.append((int(g[0]),int(np.sign(best[2])),g[6]+s0,g[6]+s1,out-g[7],g[7],i,abs(cc[i]*g[3]+cs[i]*g[4]),d.max()-g[7]))
print(dict(pc))
H=defaultdict(list);PO=[]
def zel2(x,z):
    a,b=int(np.floor(np.mean(x)/250)),int(np.floor(np.mean(z)/250));t=tile(a,b)
    if t is None:return None
    k=t.shape[0]/250;p=t[np.clip(((z-b*250)*k).astype(int),0,t.shape[0]-1),np.clip(((x-a*250)*k).astype(int),0,t.shape[1]-1)];su=p.sum(1);return ((2*p[:,1]-p[:,0]-p[:,2])/(su+1)>.045).mean(),np.median(su),su.std()/3
for c in co:H[c[:2]].append(c)
PP=[];ln=0
def bod(n,s):
    l=np.array(RD[n][4],float).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];s=min(max(s,0),d[-1]);k=min(np.searchsorted(d,s,side='right')-1,len(l)-2);t=(l[k+1]-l[k]);L=np.hypot(*t);t=t/(L or 1);p=l[k]+t*(s-d[k]);return p,t,d[-1]
for (n,sd),l in H.items():
    l.sort(key=lambda c:c[2]);R=[]
    for c in l:
        if R and c[2]-R[-1][1]<8 and abs(c[4]-R[-1][2][-1])<1.6:R[-1][1]=max(R[-1][1],c[3]);R[-1][2].append(c[4])
        else:R.append([c[2],c[3],[c[4]],c[5],[]])
        R[-1][4].append(c)
    for s0,s1,o,e,cl in R:
        o=min(6,float(np.percentile(o,75)));LT=bod(n,0)[2];s0=max(s0,0);s1=min(s1,LT)
        # prodloužit, dokud je vedle vozovky na slunci vidět zpevněný povrch
        for sm in(-1,1):
            for q in range(15):
                s_=(s0 if sm<0 else s1)+sm*2
                if s_<0 or s_>LT:break
                p,t,_=bod(n,s_);m=np.array([-t[1],t[0]])*sd;lat=np.arange(e+.4,e+o-.2,.2);al=np.arange(-1,1,.25);LA,AL=np.meshgrid(lat,al);PX=(p[0]+m[0]*LA+t[0]*AL).ravel(),(p[1]+m[1]*LA+t[1]*AL).ravel();v=zel2(*PX)
                if v is None or v[0]>.12 or v[1]<250 or v[2]>26:break
                if (tr(PX[0],PX[1])>0).mean()>.3:break
                if sm<0:s0=s_
                else:s1=s_
        if len(cl)<3 or s1-s0<13:
          for c in cl:
            pc['samostatná auta']+=1
            if c[7]>.95 and c[8]<2.2:   # posunout k vozovce
                p,t,_=bod(n,(c[2]+c[3])/2);m=np.array([-t[1],t[0]])*sd;PO.append((c[6],-m[0]*(c[8]+.1),-m[1]*(c[8]+.1)))
          continue
        if s1-s0<4:continue
        k=max(2,int(math.ceil((s1-s0)/3))+1);I=[];O=[]
        for q,s in enumerate(np.linspace(s0,s1,k)):
            p,t,_=bod(n,s);m=np.array([-t[1],t[0]])*sd;I.append(p+m*(e-.3));sh=.9 if q==0 else -.9 if q==k-1 else 0;p2,t2,_=bod(n,s+sh);m2=np.array([-t2[1],t2[0]])*sd;O.append(p2+m2*(e+o))
        ring=[round(float(v),2) for p in I+O[::-1] for v in p];PP.append([RD[n][1],ring]);ln+=s1-s0
print(dict(pc),'posunout aut',len(PO));json.dump([(i,float(a),float(b)) for i,a,b in PO],open(S+'pruhy_auta.json','w'))
print('pruhů',len(PP),'délka m',round(ln),'aut',len(co));json.dump(PP,open(S+'pruhy.json','w'))
if 'zapis' in sys.argv:D=json.load(open(Z+'zlin_sirky.json'));D['pp']=PP;json.dump(D,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);print('zapsáno')
