"""zebf.py – přesná poloha přechodu na ortofotu: fit(x,z,úhel°) -> x,z,a(rad, směr jízdy),délka napříč vozovkou,šířka pruhů,jistota"""
import numpy as np,osy73m as M,cv2
M.init()
def vyr(x,z,a,hu=6.,hv=12.,st=.1):
    u,v=np.meshgrid(np.arange(-hu,hu+.01,st),np.arange(-hv,hv+.01,st),indexing='ij');c,s=np.cos(a),np.sin(a)
    C=np.nan_to_num(M.smp(x+u*c-v*s,z+u*s+v*c)).mean(-1);L=np.log(C+10);return L-cv2.GaussianBlur(L,(0,0),14)
def env(p,st=.1):
    v=np.arange(len(p))*st;best=None
    for lam in(.9,1.,1.1,1.2):
        k=np.arange(-1.5,1.51,st);g=np.exp(-k*k/(2*.6**2))*np.exp(2j*np.pi*k/lam);g-=np.exp(-k*k/(2*.6**2))*g.sum()/np.exp(-k*k/(2*.6**2)).sum();e=np.abs(np.convolve(p,g,'same'))
        if best is None or e.max()>best[0].max():best=(e,lam)
    return best
def beh(m,c):
    if not m.any():return None
    i=np.nonzero(m)[0];i=i[np.abs(i-c).argmin()];a=b=i
    while a>0 and m[max(0,a-6):a].any():a-=1
    while b<len(m)-1 and m[b+1:b+7].any():b+=1
    return a,b
def fit(x,z,an):
    a=np.radians(an);sc=0
    for it in range(3):
        T=[]
        for d in np.radians(np.arange(-14,14.1,2) if it==0 else np.arange(-3,3.1,.5)):
            I=vyr(x,z,a+d);p=I[45:76].mean(0);e,lam=env(p);T.append((e[60:181].max(),d))
        sc,d=max(T);a+=d;I=vyr(x,z,a);p=I[45:76].mean(0);e,lam=env(p);r=beh(e>.45*e[50:191].max(),int(np.argmax(e*np.exp(-((np.arange(len(e))-120)/60)**2))))
        v0,v1=(r[0]-120)*.1,(r[1]-120)*.1
        q=p[r[0]:r[1]+1];q=q-q.mean();w=(I[:,r[0]:r[1]+1]*q).mean(1)/((q*q).mean()+1e-9);w=np.convolve(w,np.ones(5)/5,'same');t=beh(w>.5,60)
        if t is None:return None
        u0,u1=(t[0]-60)*.1,(t[1]-60)*.1
        cu,cv=(u0+u1)/2,(v0+v1)/2;c,s=np.cos(a),np.sin(a);x,z=x+cu*c-cv*s,z+cu*s+cv*c
    return x,z,a%np.pi,v1-v0,u1-u0+.1,sc
if __name__=='__main__':
    import json
    Q=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'))['z'],float).reshape(-1,5)/[20,20,1000,20,20];rng=np.random.default_rng(0);E=[]
    for q in Q[rng.permutation(len(Q))[:40]]:
        f=fit(q[0]+rng.uniform(-1,1),q[1]+rng.uniform(-1,1),np.degrees(q[2])+rng.uniform(-6,6))
        if f:E.append([np.hypot(f[0]-q[0],f[1]-q[1]),abs((f[2]-q[2]+np.pi/2)%np.pi-np.pi/2)*57.3,f[3]-q[3],f[4]-q[4],f[5]])
    E=np.array(E);print(len(E),np.percentile(np.abs(E),[50,75,90],axis=0).round(2),np.median(E,axis=0).round(2))
