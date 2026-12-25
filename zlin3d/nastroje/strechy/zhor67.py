import pickle,json,numpy as np
from jehl import D,cist
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
A=pickle.load(open('strv4_61f.pkl','rb'));B=pickle.load(open('strv4_67.pkl','rb'))
def er(M,i):
    a=np.array(M[i][1],float).reshape(-1,3);v=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);k=np.isfinite(v);return float(np.mean(np.minimum(abs(a[k,2]/10-v[k]),4))) if k.sum()>5 else None
w=[];b=[];K={tuple(e[:2]) for e in json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))['k']}
for i in A:
    if i not in B or i>=37000:continue
    if len(A[i][1])==len(B[i][1]) and np.array_equal(A[i][1],B[i][1]):continue
    x,y=er(A,i),er(B,i)
    if x is None or y is None:continue
    o=(i,round(x,2),round(y,2),len(A[i][1]),A[i][0],cist(D[i][1][0])[1] if i in D else -1)
    if y>x+.04:w.append(o)
    elif y<x-.04:b.append(o)
print('horší',len(w),'lepší',len(b),'součet m2',sum((o[2]-o[1])*o[3] for o in w),sum((o[2]-o[1])*o[3] for o in b))
w.sort(key=lambda o:o[1]-o[2]);print(w[:40]);json.dump(w,open('zhor61.json','w'))
