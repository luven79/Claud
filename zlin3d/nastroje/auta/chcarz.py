import json,math,re,numpy as np,sys
src=open('chcar2.py').read()
FX={(8075,232):1.93,(532,163):1.2,(2862,95):2.06,(8510,8):-2.9,(5273,26):-1.05}
src=src.replace("    if not c:no.append(e);continue\n    d=min(c,key=lambda t:abs(t[0]))[0]","    d=FX.get((n,int(s0)))\n    if d is None:\n        if not c:no.append(e);continue\n        d=min(c,key=lambda t:abs(t[0]))[0]\n    if (n,int(s0)) in RJ:continue")
P0=json.load(open('chcar2p.json'));RJ=set()
O=json.load(open('chcar.json'))
for j in(42,48,50,54,58,64,65,68,77,81,96,99,106,110,113,114,116):
    n,r=P0[j]
    for e in O:
        if e[0]==n and r[0]-.2<=e[1]<=r[1]+.2:RJ.add((n,int(e[1])))
exec(src.replace("'chcar2p.json','w'","'chcar3p.json','w'"))
RD=json.loads(json.loads(open('cst_66.txt').read()[5:]));l=np.array(RD[8202][4]).reshape(-1,2)
# 8202: slepá odbočka u -5400 vynechat
p=[q for q in new[8202] if not(-5402.3<q[0]<-5401.5 and 2298<q[1]<2303.5)];i=[k for k,q in enumerate(p) if q==[-5401.9,2297.5]][0];p.insert(i+1,[-5403.0,2301.6]);new[8202]=p
S=json.load(open('zaloha67/zlin_sirky.json'));ox=S['ox'];by={e[0]:e for e in ox};nn=[];zt=0
key=lambda s:(round(s[0],1),round(s[1],1),round(s[-2],1),round(s[-1],1))
sec={key(s):(e,k) for e in ox for k,s in enumerate(e[5]) if s}
for n,pt in new.items():
    f=[v for q in pt for v in q];o=RD[n][4]
    if key(o) in sec:e,k=sec[key(o)];e[5][k]=f;zt+=1
    elif n<9750 and n not in by:nn.append([n,o[0],o[1],0,0,[f]])
    else:print('nelze',n,RD[n][1:4],o[:2],n in by)
S['ox']=ox+nn;print('upraveno',zt,'nových',len(nn))
# pruhy stání vedle vozovky tam, kde se chodník posunul
CL=('primary','secondary','tertiary','residential','unclassified');q=np.array(json.load(open('zaloha67/auta_9895b.json'))['a'],float).reshape(-1,4)/[10,10,1,1];ids=set()
for e in O:
    if e[0] in new and (e[0],int(e[1])) not in RJ:ids|={i for i in e[7]}
from pruh_seg import seg
G,near=seg(RD,CL);co=[]
for i in ids:
    x,z,a=q[i,:3];t=math.radians(a);c,s=math.cos(t),math.sin(t);b=near(x,z)
    if b is None:continue
    n,ux,uz,sd,st,w=b
    if abs(c*ux+s*uz)<.96:continue
    o=abs(sd)+.95+.25
    if abs(sd)-.95-w>1.5 or o-w<.5 or o-w>4.5:continue
    co.append((n,1 if sd>0 else -1,st-2.8,st+2.8,o-w,w))
co.sort();R=[]
for c in co:
    if R and c[:2]==R[-1][0] and c[2]-R[-1][2]<(60 if c[0]==9340 else 14):R[-1][2]=max(R[-1][2],c[3]);R[-1][3].append(c[4])
    else:R.append([c[:2],c[2],c[3],[c[4]],c[5]])
pp=[];ln=0
def bod(n,s):
    l=np.array(RD[n][4],float).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];s=min(max(s,0),d[-1]);k=min(max(np.searchsorted(d,s,side='right')-1,0),len(l)-2);u=l[k+1]-l[k];L=np.hypot(*u) or 1;return l[k]+u/L*(s-d[k]),u/L,d[-1]
for (n,sd),s0,s1,o,w in R:
    LT=bod(n,0)[2];s0,s1=max(s0,0),min(s1,LT);o=min(4.5,float(np.percentile(o,80)))
    if s1-s0<5:continue
    k=max(2,int(math.ceil((s1-s0)/3))+1);I=[];U=[]
    for h,s in enumerate(np.linspace(s0,s1,k)):
        p,t,_=bod(n,s);m=np.array([-t[1],t[0]])*sd;I.append(p+m*(w-.3));sh=.9 if h==0 else -.9 if h==k-1 else 0;p,t,_=bod(n,s+sh);m=np.array([-t[1],t[0]])*sd;U.append(p+m*(w+o))
    pp.append([RD[n][1],[round(float(v),2) for p in I+U[::-1] for v in p]]);ln+=s1-s0;print(n,RD[n][3],sd,round(s0),round(s1),round(o,1),[round(float(v)) for v in I[k//2]])
S['pp']+=pp;print('pruhů',len(pp),round(ln),'m')
if 'zapis' in sys.argv:json.dump(S,open('/home/user/Claud/zlin3d/zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);json.dump({str(k):v for k,v in new.items()},open('chcar_new.json','w'));print('zapsáno')
