"""presap.py presah.txt – přesahy střech, které laser nepotvrzuje, a mezery zeď–střecha; → presah.json"""
import json,sys,numpy as np
from collections import Counter
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
J=json.loads(open(S+sys.argv[1]).read()[5:]);J=json.loads(J) if isinstance(J,str) else J
st=dict((int(a.split(' ',1)[0]),a.split(' ',1)[1]) for a in J['s'].split(','))
A=[]
for i,ar,mx,P in J['A']:
    P=np.array(P)/10.;m=P[:,3]>1.05
    if not m.any():continue
    y=np.max([np.asarray(dsm(P[:,0]+a,P[:,1]+b),float) for a in(-.5,0,.5) for b in(-.5,0,.5)],0);bad=(P[:,2]-y>1.8)&(P[:,3]>.95)
    A.append((i,ar,mx,round(float(bad.mean()),2),round(ar*float(bad.mean()),1),float(P[bad][:,0].mean()) if bad.any() else P[0,0],float(P[bad][:,1].mean()) if bad.any() else P[0,1]))
A.sort(key=lambda q:-q[4]);b=[q for q in A if q[4]>1.5]
print('střech s přesahem',len(J['A']),'>1 m',len(A),'laser nepotvrzuje (>1,5 m²)',len(b),Counter(st.get(q[0]) for q in b).most_common(25))
print([(q[0],st.get(q[0]),q[4],q[2],round(q[5]),round(q[6])) for q in b[:40]])
B=J['B'];g=[q for q in B if q[2]>=3 or q[2]>=.3*q[1]];p=[q for q in B if q[4]>=.4*q[1]]
print('mezera zeď–střecha',len(g),Counter(st.get(q[0]) for q in g).most_common(25));g.sort(key=lambda q:-q[2]/q[1]*min(q[3],4)*min(q[1],20));print([(q[0],st.get(q[0]),q[1:]) for q in g[:30]])
print('zeď nad střechou',len(p),Counter(st.get(q[0]) for q in p).most_common(12))
json.dump(dict(b=b,g=g,p=p,st=st),open(S+'presah.json','w'))
