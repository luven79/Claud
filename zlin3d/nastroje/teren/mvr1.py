import numpy as np,json
from scipy.spatial import cKDTree as T
a=np.array(json.loads(json.loads(open('vlnd.txt').read().strip()[5:]))[1]).reshape(-1,9).astype(float);np.save('vlnd.npy',a);X=a[:,1:3]/10
q=np.load('lad.npz');c=q['c'].astype(bool)&q['u'].astype(bool);x,z,y,r=[q[k][c] for k in('x','z','y','r')]
d,i=T(np.c_[x,z]).query(X,k=3,distance_upper_bound=1.5);i=np.unique(i[d<1.5]);m=np.random.default_rng(0).choice(len(x),20000,False)
i=np.r_[i,m];open('mvr.js','w').write('(()=>{const P='+json.dumps(np.round(np.c_[x[i],z[i]],2).ravel().tolist())+';const o=[];for(let k=0;k<P.length;k+=2)o.push(Math.round(H0(P[k],P[k+1])*1000));return JSON.stringify(o)})()');np.savez('mvr.npz',x=x[i],z=z[i],y=y[i],r=r[i],n=len(i)-20000);print(len(i))
