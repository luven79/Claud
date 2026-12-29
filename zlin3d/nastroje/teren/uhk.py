# uhk.py uh.txt : místa s odchylkou > .6 m, u kterých nejde o most
import json,sys,numpy as np
v=np.array(json.loads(json.loads(open(sys.argv[1]).read().strip()[5:])),float).reshape(-1,4);w,x,z,h=v[:,0],v[:,1]/10,v[:,2]/10,v[:,3]/100
F=np.load('t5/F.npy',mmap_mode='r');G=np.load('t5/Gz.npy',mmap_mode='r')
f=np.array(F[np.clip(z+6800,0,10009).round().astype(int),np.clip(x+7260,0,11269).round().astype(int)]);g=np.array(G[np.clip((z+6800)/2,0,4999).round().astype(int),np.clip((x+7250)/2,0,5624).round().astype(int)])
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
d=np.array([float(dsm(a-.75,b+.35)) for a,b in zip(x,z)]) if len(x)<1 else None
e=h-np.where(np.isfinite(f),f,g);eg=h-g
M=json.load(open('/home/user/Claud/zlin3d/zlin_mosty.json'));P=[]
import re
t=open('r55.html').read();i=t.index('const BRIDGES=');B,_=json.JSONDecoder().raw_decode(t[i+14:])
for b in B:
    p=b[3]
    for k in range(0,len(p)-2,2):P.append(p[k:k+4])
for b in M['b']+M['l']:
    p=next(q for q in b if isinstance(q,list))
    for k in range(0,len(p)-3,2):P.append(p[k:k+4])
P=np.array([q for q in P if len(q)==4],float)
def dm(a,b):
    dx,dz=P[:,2]-P[:,0],P[:,3]-P[:,1];t=np.clip(((a-P[:,0])*dx+(b-P[:,1])*dz)/np.maximum(dx*dx+dz*dz,1e-6),0,1);return np.hypot(P[:,0]+dx*t-a,P[:,1]+dz*t-b).min()
I=np.flatnonzero((abs(e)>.6)&(abs(eg)>.5));I=np.array([i for i in I if dm(x[i],z[i])>14])
u=np.zeros(len(I),bool);R=[]
for i in range(len(I)):
    if u[i]:continue
    q=(np.hypot(x[I]-x[I[i]],z[I]-z[I[i]])<40)&~u;u|=q;k=I[q];m=k[abs(e[k]).argmax()]
    R.append((int(q.sum()),int(x[m]),int(z[m]),round(float(h[m]),1),round(float(f[m]),1),round(float(g[m]),1),round(float(dsm(x[m]-.75,z[m]+.35)),1),sorted({int(a) for a in w[k]})[:4]))
R.sort(key=lambda r:-r[0]*abs(r[3]-(r[4] if r[4]==r[4] else r[5])));print(len(I),len(R));print('n x z model F dmr dsm cesty')
for r in R[:70]:print(*r)
