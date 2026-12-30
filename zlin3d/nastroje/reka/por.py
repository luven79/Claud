import json,numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
t=open('tok/wl.txt').read();i=t.index('EVAL');W=json.loads(json.loads(t[i+5:].strip()))
Z=json.load(open('tok/zt.json'));L=[];T=[]
for v in Z.values():
    for p in v[4]:
        if len(p)>1:L.append(LineString(p));T.append(v[1])
su=[l for l,k in zip(L,T) if k=='001'];po=[l for l,k in zip(L,T) if k=='004']
ts,tp=STRtree(su),STRtree(po)
dn=lambda tr,LL,p:(lambda k:LL[k].distance(p))(tr.nearest(p))
R=[]
for k,(c,w,tu,l) in enumerate(W):
    if tu or c=='river':continue
    q=[(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)]
    if len(q)<2:continue
    g=LineString(q);n=max(2,int(g.length/3)+1)
    st=[]
    for s in np.linspace(0,g.length,n):
        p=g.interpolate(s);a=dn(ts,su,p);b=dn(tp,po,p);st.append((a,b))
    st=np.array(st);ds=g.length/(n-1)
    pod=((st[:,1]<4)&(st[:,0]>st[:,1]+.5)).sum()*ds;nic=((st.min(1)>12)).sum()*ds
    if pod>5 or nic>12:R.append((round(pod),round(nic),k,c,round(g.length),[round(v) for v in g.bounds]))
R.sort(reverse=True)
print(len(R),'celkem pod',sum(r[0] for r in R),'nic',sum(r[1] for r in R))
for r in R[:70]:print(*r)
# opacne: povrchove toky ZABAGED, ktere v modelu chybi
M=[LineString([(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)]) for c,w,tu,l in W if len(l)>3 and not tu];tm=STRtree(M);ch=[]
for g in su:
    n=max(2,int(g.length/5)+1);b=[dn(tm,M,g.interpolate(s)) for s in np.linspace(0,g.length,n)]
    x=(np.array(b)>12).sum()*g.length/(n-1)
    if x>30:ch.append((round(x),round(g.length),[round(v) for v in g.bounds]))
ch.sort(reverse=True);print('chybi',len(ch),sum(c[0] for c in ch));print(*ch[:25],sep='\n')
