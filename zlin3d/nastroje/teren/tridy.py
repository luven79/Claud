import numpy as np,json,sys
from scipy.spatial import cKDTree
o,nm,fl,w=json.loads(json.loads(open(f'pric_{sys.argv[1]}.txt').read()[5:]));a=np.array(o).reshape(-1,7)
P=np.load('pas2.npz');X,Z,Y,V=P['X'],P['Z'],P['Y'],P['V'];C=V>=40;X,Z,Y=X[C],Z[C],Y[C];tr=cKDTree(np.c_[X,Z]);T=np.load('pasT.npy')
R=[l for l in json.loads(json.loads(open('rds2.txt').read()[5:]))[0]]
D=json.load(open('/home/user/Claud/zlin3d/zlin_zdi.json'));Pt=np.zeros((1001,1127),int);Pt[:-1,:-1][np.load('t5/C.npy')]=2
for c,m in((D['d'],5),(D['c'],10)):
    c=np.array(c).reshape(-1,2);Pt[c[:,1],c[:,0]+376]=m
for k,n in((2,'příjezdy'),(3,'chodníky')):
    b=a[a[:,1]==k];s=abs(b[:,4])/10;B=b[s>5];q=tr.query_ball_point(B[:,2:4],1.6);c=np.array([len(t) for t in q])
    # sklon cíle: rozptyl výšek cílů v okruhu 1,6 m
    sp=np.array([np.ptp(Y[t]) if len(t)>1 else np.nan for t in q]);pt=Pt[((B[:,3]+6800)//10).clip(0,1000),((B[:,2]+7260)//10).clip(0,1126)]
    print(n,len(B),'bez cíle cesty (<3 body)',(c<3).sum(),'| cíl rovný, model ne',((c>=3)&(sp<.12)).sum(),'| cíl sám různý',((c>=3)&(sp>=.12)).sum())
    for m in(0,2,5,10):print('   buňka',m,'bez',((pt==m)&(c<3)).sum(),'rovný',((pt==m)&(c>=3)&(sp<.12)).sum(),'různý',((pt==m)&(c>=3)&(sp>=.12)).sum())
    np.save(f'tr{k}.npy',np.c_[B,c,np.nan_to_num(sp*100),pt])
