import json,sys,numpy as np
from osy73s import P,D
from osy73w import pas
R=json.load(open('osy73f.json'));NW={}
for k,(K,s,w) in R.items():
    k=int(k);L=D[k][0][-1];q=[[K[0][0]*0,s[0]-w/2,s[0]+w/2]]+[[a[0],b-w/2,b+w/2] for a,b in zip(K,s)]+[[L,s[-1]-w/2,s[-1]+w/2]];NW[k]=q
if __name__=='__main__':
    FT=('footway','path','cycleway','pedestrian');rnd=np.random.default_rng(int(sys.argv[2]));c=sys.argv[1]
    def v(k):s=max(abs(x) for x in R[str(k)][1]);return s+abs(R[str(k)][2]-(P[k][2] or 5))*.5
    if c=='u':L=[k for k in NW if P[k][1] not in FT]
    else:L=[k for k in NW if P[k][1] in FT]
    L=[k for k in L if D[k][0][-1]>30];
    if len(sys.argv)>4:L.sort(key=lambda k:-v(k));L=L[int(sys.argv[4]):int(sys.argv[4])+12]
    else:L=list(rnd.permutation(L)[:12])
    Q=[]
    for k in L:
        K=R[str(k)][0];t=K[len(K)//2][0];Q.append((k,max(0.5,min(t-50,D[k][0][-1]-100))))
    pas(Q,sys.argv[3],NW)
