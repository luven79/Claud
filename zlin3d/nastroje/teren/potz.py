import json,numpy as np,sys
sys.argv=['x'];exec(open('hra78.py').read().split("def rozhod")[0])
import osy73m as M;M.init()
W=json.loads(json.loads(open('wlx.txt').read().strip()[5:]));G=np.load('hrM.npy',mmap_mode='r');R=[]
B=json.load(open('/home/user/Claud/zlin3d/zlin_mosty.json'))['b'];P=[]
rd=json.loads(json.loads(open('rdx.txt').read().strip()[5:])) if 0 else None
for i,c,w,tu,l in W:
    if tu or c=='river':continue
    p=np.array(l).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<4:continue
    s=np.arange(0,d[-1],1.);x=np.interp(s,d,p[:,0]);z=np.interp(s,d,p[:,1])
    q=[];
    for a in(-1,0,1):
        for b in(-1,0,1):q.append(np.nan_to_num(M.smp((x+a)[None],(z+b)[None]))[0])
    q=np.stack(q);m=q.mean(0);sd=q.mean(2).std(0);v=m.mean(1);ng=(m[:,1]-(m[:,0]+m[:,2])/2)/np.maximum(v,1)
    ok=(v>75)&(ng<.035)&(sd<22)
    k=0
    while k<len(s):
        if ok[k]:
            e=k
            while e+1<len(s) and ok[max(0,e+1-1):e+4].sum()>=3:e+=1
            if e-k>=9:R.append((e-k,i,int(x[k]),int(z[k]),int(x[e]),int(z[e]),int(v[k:e].mean())))
            k=e+1
        else:k+=1
R.sort(reverse=True);print(len(R))
for r in R[:90]:print(*r)
json.dump(R,open('potz.json','w'))
