import json,numpy as np
from osy73s import P,D
from osy73n import NW,R
from osy73w import pas
FT=('footway','path','cycleway','pedestrian');U=[];F=[]
for k in NW:
    K,s,w=R[str(k)];m=max(abs(x) for x in s);g=w-(P[k][2] or 5);L=D[k][0][-1]
    if P[k][1] in FT:
        if m>1.5:F.append((k,m*min(L,200)))
    elif g>1.1 or m>1.4:U.append((k,(max(g,0)+m)*min(L,200)))
U.sort(key=lambda a:-a[1]);F.sort(key=lambda a:-a[1]);print(len(U),len(F))
json.dump([[a[0] for a in U],[a[0] for a in F]],open('osy73r.json','w'))
if __name__=='__main__':
    from multiprocessing import Pool
    def j(a):
        n,L=a;Q=[]
        for k in L:K=R[str(k)][0];t=K[len(K)//2][0];Q.append((k,max(.5,min(t-50,D[k][0][-1]-100))))
        pas(Q,n,NW)
    J=[(f'r73u{i//14}.jpg',[a[0] for a in U[i:i+14]]) for i in range(0,len(U),14)]+[(f'r73f{i//14}.jpg',[a[0] for a in F[i:i+14]]) for i in range(0,len(F),14)]
    with Pool(4) as p:p.map(j,J)
    print([a[0] for a in J])
