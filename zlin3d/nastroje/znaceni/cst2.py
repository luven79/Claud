"""cst2.py – další zárodky řad stání: z natočení zaparkovaných aut a vedle už potvrzených řad (stan83o.json); doplní cst.json → cst_a.json"""
import json,sys,os
src=open('stan83.py').read().split("def dlz")[0].split('"""',2)[2];exec(src)
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
SD=[]
for x,z,g,_ in A:
    a=np.radians(g);SD.append((x/10,z/10,a))
def lat(S,smer):
    """profil napříč (±11 m) přes středy S (x,z,a), čáry ve směru a"""
    S=np.array(S);u,v=np.cos(S[:,2]),np.sin(S[:,2]);t=np.arange(-11,11.01,.125);q=np.arange(-1.7,1.71,.425)
    X=S[:,0,None,None]+q[None,:,None]*u[:,None,None]-t[None,None]*v[:,None,None];Z=S[:,1,None,None]+q[None,:,None]*v[:,None,None]+t[None,None]*u[:,None,None]
    L=np.log(smp(X,Z)+8);c=L;R=[]
    lo=np.roll(L,6,2);hi=np.roll(L,-6,2);cn=np.minimum(L-lo,L-hi)[:,:,8:-8];fr=(cn>.02).mean(1);md=np.median(cn,1);rl=(lo.std(1)+hi.std(1))[:,8:-8]/2;df=abs(np.median(lo,1)-np.median(hi,1))[:,8:-8];T=t[8:-8]
    sc=np.where((fr>.75)&(md>.025)&(rl<.12)&(df<.16),md,0)
    for i in range(len(S)):
        p=[];w=sc[i].copy()
        while w.max()>0:
            j=int(w.argmax());p.append(T[j]);w[abs(T-T[j])<1.6]=0
        p=np.sort(p)
        if len(p)<3:continue
        best=None
        for st in np.arange(2.2,3.31,.05):
            for b in p:
                n=np.round((p-b)/st);e=abs(p-b-n*st)<.2;m=len(set(n[e]))
                if m>=3 and (best is None or m>best[0]):best=(m,p[e],st)
        if best and best[0]>=3 and best[0]>=len(p)*.6:
            x,z,a=S[i];u_,v_=np.cos(a),np.sin(a);R.append([round(x,1),round(z,1),best[0],round(float(best[2]),2),0,0,0,.1,[[round(float(x-t_*v_),2),round(float(z+t_*u_),2),round(float(u_),3),round(float(v_),3),.1] for t_ in best[1]]])
    return R
# směr v datech aut: zkusit obě osy
R=[]
for d in(0,np.pi/2):
    Q=[(x,z,a+d) for x,z,a in SD]
    n0=len(R)
    for i in range(0,len(Q),2000):R+=lat(Q[i:i+2000],0)
    print('auta',d,len(R)-n0)
if os.path.exists('stan83o.json'):
    n0=len(R);Q=[]
    for o in json.load(open('stan83o.json')):
        L=[l for l in o['L'] if not l[4]];l0=np.array(L)
        for l in L[::4]:
            cx,cz=(l[0]+l[2])/2,(l[1]+l[3])/2;a=np.arctan2(l[3]-l[1],l[2]-l[0])
            for s_ in np.r_[np.arange(-24,-3.9,1),np.arange(4,24.1,1)]:Q.append((cx+s_*np.cos(a),cz+s_*np.sin(a),a))
    for i in range(0,len(Q),2000):R+=lat(Q[i:i+2000],0)
    print('sousedé',len(R)-n0,'z',len(Q))
C=json.load(open('cst.json'));print(len(C),len(R));json.dump(C+R,open('cst_a.json','w'))
