# posun chodníků, které vedou přes stojící auta, vedle řady; k tomu pruhy stání
import numpy as np,json,math
from collections import defaultdict
from autkl import *
import autg_f as g
from PIL import Image,ImageDraw
RD=json.loads(json.loads(open('cst.txt').read()[5:]));A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
cx,cz,ct=A[:,0]/10,A[:,1]/10,np.radians(A[:,2]);q=np.load('autch.npy');W=('footway','path');CL=('primary','secondary','tertiary','residential','unclassified','service')
bad=np.flatnonzero(q[:,4]>.12)
def pr(l,x,z):
    b=None;s=0
    for p,r in zip(l,l[1:]):
        d=np.hypot(*(r-p))
        if d<.01:continue
        u=(r-p)/d;t=(x-p[0])*u[0]+(z-p[1])*u[1];tt=min(max(t,0),d);e=math.hypot(p[0]+u[0]*tt-x,p[1]+u[1]*tt-z);sd=-(x-p[0])*u[1]+(z-p[1])*u[0]
        if b is None or e<b[0]:b=(e,sd,s+tt,u)
        s+=d
    return b
def gr(X,Z):
    v=[]
    for x,z in zip(X,Z):
        im=np.asarray(g.vyr(x,z,.4,6),'f4').reshape(-1,3).mean(0);v.append((2*im[1]-im[0]-im[2])/(im.sum()+1))
    return np.array(v)
RL=[];
for n,r in enumerate(RD):
    l=np.array(r[4],float).reshape(-1,2);RL.append((l,l.min(0)-12,l.max(0)+12) if len(l)>1 else None)
own=defaultdict(list)
for i in bad:
    bb=None
    for n,r in enumerate(RD):
        if r[1] not in W or RL[n] is None or r[6]:continue
        l,a,b=RL[n]
        if not(a[0]<cx[i]<b[0] and a[1]<cz[i]<b[1]):continue
        e=pr(l,cx[i],cz[i])
        if e[0]<3.4 and (bb is None or e[0]<bb[0]):bb=(e[0],n)
    if bb:own[bb[1]].append(i)
out=[]
for n,I in own.items():
    l=RL[n][0];LT=np.hypot(*np.diff(l,axis=0).T).sum();w=RD[n][2] or 2.2;a,b=RL[n][1:]
    T=[]
    for i in np.flatnonzero((cx>a[0])&(cx<b[0])&(cz>a[1])&(cz<b[1])):
        e=pr(l,cx[i],cz[i]);c,s=math.cos(ct[i]),math.sin(ct[i]);p=[(cx[i]+c*h*2.25-s*k*.95,cz[i]+s*h*2.25+c*k*.95) for h in(-1,1) for k in(-1,1)];P=[pr(l,*o) for o in p]
        lo,hi=min(o[1] for o in P),max(o[1] for o in P);s0,s1=min(o[2] for o in P),max(o[2] for o in P)
        if e[0]>8 or s1-s0<.8:continue
        T.append((s0,s1,lo,hi,i,abs(c*e[3][0]+s*e[3][1])))
    T=sorted(t for t in T if t[2]<w/2-.1 and t[3]>-w/2+.1);R=[]
    for t in T:
        if R and t[0]-R[-1][1]<16:R[-1][1]=max(R[-1][1],t[1]);R[-1][2].append(t)
        else:R.append([t[0],t[1],[t]])
    for s0,s1,ts in R:
        lo,hi=min(t[2] for t in ts),max(t[3] for t in ts);ka=[]
        for d in(hi+w/2+.25,lo-w/2-.25):
            S=np.linspace(max(s0,0),min(s1,LT),max(3,int((s1-s0)/3)));X=[];Z=[];rc=0
            cs=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]
            for s in S:
                k=min(max(np.searchsorted(cs,s,side='right')-1,0),len(l)-2);u=(l[k+1]-l[k])/max(cs[k+1]-cs[k],.01);p=l[k]+u*(s-cs[k]);X.append(p[0]-u[1]*d);Z.append(p[1]+u[0]*d)
            for x,z in zip(X,Z):
                for m,r in enumerate(RD):
                    if r[1] in CL and RL[m] and (RL[m][1]<(x,z)).all() and (RL[m][2]>(x,z)).all() and pr(RL[m][0],x,z)[0]<(r[2] or 5)/2+.3:rc+=1;break
            ka.append((round(d,2),round(float(np.median(gr(X,Z))),3),round(rc/len(S),2)))
        out.append((n,round(s0,1),round(s1,1),round(LT,1),len(ts),round(np.mean([t[5] for t in ts]),2),ka,[int(t[4]) for t in ts]))
out.sort(key=lambda o:-o[4]);json.dump(out,open('chcar.json','w'))
for k,o in enumerate(out):print(k,o[:7])
