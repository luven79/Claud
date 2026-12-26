import sys,numpy as np,json
typ=sys.argv[1];p=np.load('autpos.npy');A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
u=np.isnan(p[:,0]);q=np.c_[A[:,0]/10,A[:,1]/10,A[:,2]]
if typ=='n':L=np.flatnonzero(u)
elif typ=='h':L=np.flatnonzero(~u);L=L[np.argsort(p[L,3])][:840];q=p[:,:3]
else:L=np.random.default_rng(9).permutation(np.flatnonzero(~u))[:280];q=p[:,:3]
L=L[np.lexsort((q[L,1]//250,q[L,0]//250))];np.save('ao%s.npy'%typ,L)
s=open('autg3.py').read();i=s.index('A=np.array(json');j=s.index("L=v[:,0].astype(int)");k=s.index('\n',j);exec((s[:i]+s[k:]).replace('ai{p','ao%s{p'%typ))
