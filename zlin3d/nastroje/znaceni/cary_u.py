import json,sys,numpy as np
Z=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));K=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'));V=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
def uk(x0,x1,z0,z1):
    for i,l in enumerate(Z['l']):
        p=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20;m=p.mean(0)
        if x0<m[0]<x1 and z0<m[1]<z1:print('l',i,l[0],p.round(1).tolist())
    r=Z['r']
    if 0:pass
    for k in('pk',):
        for i,p in enumerate(V.get(k,[])):
            q=np.array(p,float).reshape(-1,2);m=q.mean(0)
            if x0<m[0]<x1 and z0<m[1]<z1:print(k,i,q.round(1).tolist())
    for k in K:
        if isinstance(K[k],list):
            for i,p in enumerate(K[k]):
                try:
                    f=[v for v in (p if not isinstance(p[-1],list) else p[-1]) if isinstance(v,(int,float))]
                    if len(f)>=4:
                        q=np.array(f[:len(f)//2*2],float).reshape(-1,2);m=q.mean(0)
                        if x0<m[0]<x1 and z0<m[1]<z1:print('s',k,i,str(p)[:150])
                except Exception as e:pass
if __name__=='__main__':uk(*map(float,sys.argv[1:5]))
