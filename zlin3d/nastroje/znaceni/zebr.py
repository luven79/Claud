"""zebr.py k n – konečné doladění přechodů po pruzích: ze startovního obdélníku (x,z,úhel pruhu,šířka vozovky,délka pruhu,zkos)
 najde rozteč, fázi, úhel a skutečný rozsah; vybere nejlepší start. -> zeb/r{k}.json [zdroj,x,z,[pruhy x,z],a,délka pruhu,rozteč,skóre]"""
import json,sys,numpy as np,cv2,osy73m as M
M.init()
def lad(x,z,a,E,L,sk=0.,da=6,ext=6,pev=False):
    x,z,a,E,L=map(float,(x,z,a,E,L));best=None;dv=.08
    V=np.arange(-E/2-ext,E/2+ext+.01,dv);U=np.arange(-L/2-.0,L/2+.01,.25)
    core=np.abs(V)<=E/2+.3
    for d in np.arange(-da,da+.1,1.5):
        A=a+np.radians(d);c,s=np.cos(A),np.sin(A);uu,vv=np.meshgrid(U*.8,V);uu=uu+sk*vv
        I=np.log(np.nan_to_num(M.smp(x+uu*c-vv*s,z+uu*s+vv*c)).mean(-1)+10);p=I.mean(1);p=p-cv2.GaussianBlur(p[:,None],(1,69),.1,sigmaY=.9/dv,borderType=cv2.BORDER_REFLECT)[:,0]
        for lam in np.arange(.88,1.36,.02):
            q=(p[core]*np.exp(-2j*np.pi*V[core]/lam)).sum()/core.sum()*2;m=abs(q)
            if best is None or m>best[0]:best=(m,A,lam,np.angle(q)/(2*np.pi)*lam)
    m,A,lam,ph=best;c,s=np.cos(A),np.sin(A)
    ph=-ph
    g=lambda v,l=L*.8:(lambda t:np.log(np.nan_to_num(M.smp(x+(t[None]+sk*v[:,None])*c-v[:,None]*s,z+(t[None]+sk*v[:,None])*s+v[:,None]*c)).mean(-1)+10).mean(1))(np.linspace(-l/2,l/2,9))
    ks=np.arange(np.ceil((-E/2-ext-ph)/lam),np.floor((E/2+ext-ph)/lam)+1);v=ph+ks*lam
    # jemné posunutí fáze
    f=np.array([(g(v+o)-.5*(g(v+o-lam/2)+g(v+o+lam/2)))[np.abs(v)<=E/2+.2].mean() for o in np.arange(-.3,.31,.06)])
    v=v+np.arange(-.3,.31,.06)[f.argmax()]
    k=np.minimum(g(v)-g(v-lam/2),g(v)-g(v+lam/2));k2=g(v)-.5*(g(v-lam/2)+g(v+lam/2));ok=(k2>.05)&(k>-.02)
    inn=np.abs(v)<=E/2+.1
    if not(ok&inn).any():return None
    if pev:kp=inn
    else:
        i0=np.nonzero(ok&inn)[0];lo,hi=i0[0],i0[-1]
        while True:
            n=[j for j in range(max(0,lo-2),lo) if ok[j]]
            if n and k2[n[0]]>.07:lo=n[0]
            else:break
        while True:
            n=[j for j in range(hi+1,min(len(v),hi+3)) if ok[j]]
            if n and k2[n[-1]]>.07:hi=n[-1]
            else:break
        md=np.median(k2[lo:hi+1][ok[lo:hi+1]])
        while hi-lo>2 and (k2[lo]<.45*md or not ok[lo]):lo+=1
        while hi-lo>2 and (k2[hi]<.45*md or not ok[hi]):hi-=1
        kp=np.zeros(len(v),bool);kp[lo:hi+1]=True
    vs=v[kp]
    # rozsah pruhu podél u
    w=v[kp&ok];t=np.arange(-L/2-1.6,L/2+1.61,.1);T,Vv=np.meshgrid(t,w);h=lambda o:np.log(np.nan_to_num(M.smp(x+(T+sk*Vv)*c-(Vv+o)*s,z+(T+sk*Vv)*s+(Vv+o)*c)).mean(-1)+10)
    pr=np.median(h(0)-.5*(h(lam/2)+h(-lam/2)),0);pr=np.convolve(pr,np.ones(3)/3,'same');hm=np.percentile(pr[np.abs(t)<L/2],70);on=pr>.5*hm;i=np.abs(t).argmin()
    if not on[i]:
        j=np.nonzero(on)[0];i=j[np.abs(j-i).argmin()] if len(j) else i
    ix=np.nonzero(on)[0];S=[g for g in np.split(ix,np.nonzero(np.diff(ix)>1)[0]+1) if len(g)>=8] if len(ix) else []
    S=[g for g in S if t[g].mean()>-L/2-.6 and t[g].mean()<L/2+.6];G=[]
    if S:
        b=max(range(len(S)),key=lambda q:pr[S[q]].sum());G=[S[b]]
        for q in range(b-1,-1,-1):
            if t[G[0][0]]-t[S[q][-1]]<1.0:G.insert(0,S[q])
            else:break
        for q in range(b+1,len(S)):
            if t[S[q][0]]-t[G[-1][-1]]<1.0:G.append(S[q])
            else:break
    if G and 1.6<t[G[-1][-1]]-t[G[0][0]]<6.2:
        u0,u1=t[G[0][0]],t[G[-1][-1]];LL=u1-u0+.1;uc=(u0+u1)/2;sg=[[round(float(t[g[0]]-uc),2),round(float(t[g[-1]]-uc),2)] for g in G]
    else:LL,uc=L,0.;sg=[[-L/2,L/2]]
    P=[[round(float(x+(uc+sk*q)*c-q*s),2),round(float(z+(uc+sk*q)*s+q*c),2)] for q in vs]
    return dict(p=P,sg=sg,a=float(A),L=float(LL),lam=float(lam),sc=float(np.clip(k2[kp],-.05,.4).sum()),n=int((kp&ok).sum()))
if __name__=='__main__':
    O=json.load(open('zeb/vm.json'));Q=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'))['z'],float).reshape(-1,5)/[20,20,1000,20,20];r=np.radians
    D=json.load(open('zeb/d.json'));job=[]
    N={1:[0],2:[0],5:[0],6:[1],7:[0],8:[0,1],9:[0],11:[0],14:[0],15:[0],16:[0],18:[0],19:[0],22:[0],25:[0],26:[0],29:[0],30:[0],31:[0],33:[0],34:[0],36:[0,1],38:[0],40:[0],41:[1],42:[0],45:[0],46:[0],47:[0],48:[1],49:[0,1],51:[0],53:[0,1],54:[0],56:[0],57:[0],60:[0],61:[1],63:[1],65:[0],67:[0],68:[0,1],69:[0,1],77:[0]}
    for i,F in N.items():
        for f in F:job.append((f'N{i}',[O[i][1][f][:5]],0.,6))
    for i in(9,10,12,14,15,22,24):job.append((f'D{i}',[D[i][:5]],0.,6))
    R=lambda n,*q:job.append((n,[(q[0],q[1],r(q[2]),q[3],q[4])],q[5],q[6]))
    R('M0',-753,-192,75,7,2.6,-.35,12);R('M9',65.3,-991.6,85,2.6,3.4,0,10);R('M10',148.8,282.8,0,7.5,4,0,6);R('M12',-991.5,497.4,80,6,3.4,0,10)
    R('M13',-5380,2151.8,-15,6,3.6,0,8);R('M14',-631.6,632.6,83,5,3.2,0,8);R('M17',-771.1,-271.3,85,4.5,3,0,10);R('M20',-4117.3,1680.3,68,11,3,0,8);R('M23',-5745.8,2253.2,-6,7.5,4.2,0,8)
    R('M24',-979.3,-148.2,-3,2.6,2.9,0,8);R('M44',-4690,1848.7,95,9.5,2.6,.5,12);R('M50',158.3,-988,-14,7,3.8,0,6);R('M64',-514.2,-287.2,10,7,2.8,.75,12);R('M65a',-3849.7,1381.6,60,4,3.4,0,18);R('M65c',-3849.2,1388.3,50,4,3.2,0,15)
    R('M66',1825.4,90.6,-6,7,2.8,-.1,10);R('M70',-999,-288.3,83,7,3,0,12);R('M74',748.5,-374.7,102,9,2.8,0,14);R('M75',664.4,-265.8,12,4.5,2.2,.1,10)
    0 and job.append(('M55',[Q[np.hypot(Q[:,0]-O[55][0][2],Q[:,1]-O[55][0][3]).argmin()]],0.,6))
    for s,U in O[78:]:
        q=Q[s[1]] if np.hypot(*(Q[s[1]][:2]-[s[2],s[3]]))<1 else [s[2],s[3],*Q[np.hypot(Q[:,0]-s[2],Q[:,1]-s[3]).argmin()][2:]]
        c,sn=np.cos(q[2]),np.sin(q[2]);C=[list(q)]
        for f in U:
            dx,dz=f[0]-q[0],f[1]-q[1];da=abs((f[2]-q[2]+np.pi/2)%np.pi-np.pi/2)
            if abs(dx*c+dz*sn)<1.6 and abs(-dx*sn+dz*c)<q[3]/2+1 and da<.2 and f[4]<5.5:C.append(f[:5])
        job.append((f'E{s[1]}',C,0.,3))
    k,n=map(int,sys.argv[1:]);res=[]
    for nm,C,sk,da in job[k::n]:
        B=[b for b in(lad(*q[:5],sk=sk,da=da,ext=(0.6 if nm[0]=='M' else 4)) for q in C) if b]
        res.append([nm,[float(v) for v in C[0]],max(B,key=lambda b:b['sc']) if B else None])
    json.dump(res,open(f'zeb/r{k}.json','w'));print(len(job))
