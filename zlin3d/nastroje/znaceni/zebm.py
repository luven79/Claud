"""zebm.py k n – přeměření všech přechodů (stávající + nálezy sítě) i po částech s ostrůvkem -> zeb/m{k}.json [místo,[x,z,a,délka,šířka,síla]…]"""
import json,sys,numpy as np,zebf as F
k,n=int(sys.argv[1]),int(sys.argv[2])
Q=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'))['z'],float).reshape(-1,5)/[20,20,1000,20,20]
S=[['E',i,q[0],q[1],np.degrees(q[2]),q[3],q[4]] for i,q in enumerate(Q)]+[['N',i,*q[2:5]] for i,q in enumerate(json.load(open('zeb/sez.json'))) if q[0]=='Z']
O=[]
for s in S[k::n]:
    x,z,a=s[2:5];R=[];A0=[a] if s[0]=='E' or s[1]<140 else range(0,180,12)
    for aa in A0:
        c,sn=np.cos(np.radians(aa)),np.sin(np.radians(aa))
        for dv in(0,-3.5,3.5,-7,7):
            for du in((0,) if dv else (0,-1.5,1.5)):
                try:f=F.fit(x-dv*sn+du*c,z+dv*c+du*sn,aa)
                except Exception:f=None
                if f and f[5]>.75 and 1.8<f[4]<6 and 2.3<f[3]<17 and np.hypot(f[0]-x,f[1]-z)<14:R.append([round(float(v),3) for v in f])
    R.sort(key=lambda f:-f[5]*min(f[3],9)**.5);U=[]
    for f in R:
        ok=1
        for g in U:
            dx,dz=f[0]-g[0],f[1]-g[1];u=dx*np.cos(g[2])+dz*np.sin(g[2]);v=-dx*np.sin(g[2])+dz*np.cos(g[2])
            if abs(u)<(f[4]+g[4])/2*.8 and abs(v)<(f[3]+g[3])/2*.85:ok=0
        if ok:U.append(f)
    O.append([s,U])
json.dump(O,open(f'zeb/m{k}.json','w'))
