import json,numpy as np
exec(open('uhp.py').read().split("print(len(x)")[0].replace('sys.argv[1]',"'uh.txt'"))
W=json.load(open('sirkyD.json')) if 0 else {}
from shapely.geometry import LineString
def mk(ids,box):
    o=[]
    for w in ids:
        k=np.flatnonzero((v[:,0]==w)&(x>box[0])&(x<box[1])&(z>box[2])&(z<box[3]))
        if len(k)<2:continue
        # rozdělit na souvislé kusy
        P=np.c_[x[k],z[k]];cut=[0]+[i+1 for i in range(len(k)-1) if k[i+1]!=k[i]+1 or np.hypot(*(P[i+1]-P[i]))>9]+[len(k)]
        for a,b in zip(cut,cut[1:]):
            if b-a>1:o.append([w]+[round(float(q),1) for q in np.array(LineString(P[a:b]).simplify(.25).coords).ravel()])
    return o
S=mk([535,1014,1021,1022,3696,3936,3937,3938,3939,3941,3942,3972,3973,3974,9750],(85,262,-620,-435));N=mk([3862,3863,3864,3865,3866,3869,3872,3877,3879,4113,4114,4122],(215,350,250,425))
print(len(S),len(N),sum(map(len,S+N)));json.dump([S,N],open('cu.json','w'))
