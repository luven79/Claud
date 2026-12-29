import json,sys,numpy as np
v=np.array(json.loads(json.loads(open(sys.argv[1]).read().strip()[5:])),float).reshape(-1,4);x,z,h=v[:,1]/10,v[:,2]/10,v[:,3]/100
F=np.load('t5/F.npy',mmap_mode='r');G=np.load('t5/Gz.npy',mmap_mode='r')
f=np.array(F[np.clip(z+6800,0,10009).round().astype(int),np.clip(x+7260,0,11269).round().astype(int)]);g=np.array(G[np.clip((z+6800)/2,0,4999).round().astype(int),np.clip((x+7250)/2,0,5624).round().astype(int)])
f=np.where(np.isfinite(f),f,g);e=h-f;print(len(x),np.percentile(abs(e),[50,90,99,99.9]).round(2),'>.35 m',(abs(e)>.35).sum(),'>1 m',(abs(e)>1).sum())
b=np.flatnonzero(abs(e)>.6);u=np.zeros(len(b),bool);R=[]
for i in range(len(b)):
    if u[i]:continue
    q=(np.hypot(x[b]-x[b[i]],z[b]-z[b[i]])<45)&~u;u|=q;k=b[q];w=k[abs(e[k]).argmax()];R.append((int(q.sum()),int(x[w]),int(z[w]),round(float(e[w]),2)))
R.sort(key=lambda r:-r[0]*abs(r[3]));print(len(R));print(R[:60])
