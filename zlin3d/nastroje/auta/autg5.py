import sys,re
s=open('autg3.py').read();lo,hi,jm,typ=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],sys.argv[4]
i=s.index('A=np.array(json');j=s.index("L=v[:,0].astype(int)");k=s.index('\n',j)
s=s[:i]+f"""v=np.load('autvs3.npy');A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
q=v[:,2:5] if '{typ}'=='n' else np.c_[A[:,0]/10,A[:,1]/10,A[:,2]]
L=np.flatnonzero((v[:,1]>={lo})&(v[:,1]<{hi}));L=np.random.default_rng(5).permutation(L)[:280] if '{typ}'!='v' else L;L=L[np.lexsort((q[L,1]//250,q[L,0]//250))];np.save('{jm}.npy',L)"""+s[k:]
exec(s.replace('ai{p','%s{p'%jm))
