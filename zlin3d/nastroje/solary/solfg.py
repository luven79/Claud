# příznaky pro třídění panel / stín; python3 solf.py -> sola/featg.npy (pořadí jako solv.A)
exec(open('/tmp/claude-0/s/296628641854/scratchpad/solb.py').read().split("for i,q in sorted(B")[0].replace("int(sys.argv[1]),int(sys.argv[2])","0,1"))
A=[e for w in range(4) for e in json.load(open(S+f'sola/g{w}.json'))];A.sort(key=lambda e:-e[6]*min(2,(e[3]*e[4])**.25))
ORD=sorted(range(len(A)),key=lambda k:(A[k][1]//250,A[k][2]//250));Fe=np.zeros((len(A),44),np.float32)
PS=[.6,.8,1.0,1.07,1.14,1.3,1.5,1.62,1.72,1.82,2.1]
for n_,k in enumerate(ORD):
    e=A[k];an=math.radians(e[5]);W,H=int(e[3]/P)+12,int(e[4]/P)+12;f=crop(e[1],e[2],an,W,H).astype(np.float32);l=f.mean(2);i=(slice(6,-6),slice(6,-6));li=l[i];br=(f[...,2]-f[...,0]);g=f[...,1]-(f[...,0]+f[...,2])/2
    rg=np.concatenate([l[:3].ravel(),l[-3:].ravel(),l[:,:3].ravel(),l[:,-3:].ravel()]);v=[li.mean(),li.std(),*np.percentile(li,[5,25,75,95]),br[i].mean(),br[i].std(),g[i].mean(),g[i].std(),rg.mean(),rg.std(),e[3],e[4],e[6]]
    hp=li-cv2.GaussianBlur(li,(0,0),9);hp=np.clip(hp,-30,30);v+=[np.abs(np.diff(li,axis=0)).mean(),np.abs(np.diff(li,axis=1)).mean()]
    for ax in(0,1):
        t=np.arange(li.shape[1-ax])*P;tr=[]
        for p_ in PS:tr.append(2*np.abs((hp*np.exp(-2j*np.pi*(t[None,:] if ax==0 else t[:,None])/p_)).mean(1-ax)).mean())
        v+=tr
    pr0,pr1=hp.mean(0),hp.mean(1);res=hp-pr0[None]-pr1[:,None];v+=[pr0.std(),pr1.std(),res.std(),pr0.max(),pr1.max()]
    Fe[k,:len(v)]=v
np.save(S+'sola/featg.npy',Fe);print(Fe.shape,len(v))
