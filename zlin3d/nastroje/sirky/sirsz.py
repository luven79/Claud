# sirsz.py : potvrzené širší ulice -> klíč ox (osa posunutá o změřený posun, u konců na původní místo)
import json,numpy as np
Z='/home/user/Claud/zlin3d/zlin_sirky.json';si=json.load(open(Z));C={c[0]:c for c in json.loads(json.loads(open('cst2.txt').read()[5:]))};R={r[2]:r for r in json.load(open('sirs.json'))}
def osa(i,of,ta=8):
    l=np.array(C[i][4],float).reshape(-1,2);s=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];t=np.unique(np.r_[s,np.arange(0,s[-1],10)]) if callable(of) or abs(of)>.3 else s
    x,z=np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1]);g=np.stack([np.gradient(np.interp(np.r_[t],s,l[:,k]),t) for k in(0,1)],1);g/=np.hypot(*g.T)[:,None]+1e-9
    o=np.array([of(a,b,q) for a,b,q in zip(x,z,t)]) if callable(of) else np.full(len(t),of if abs(of)>.3 else 0.)
    o=o*np.clip(np.minimum(t,s[-1]-t)/ta,0,1);return np.round(np.c_[x-g[:,1]*o,z+g[:,0]*o],1)
si['ox']=[q for q in si['ox'] if q[0] not in set(R)|{2298}];n=0
for i,w in((6018,8),(6349,6.5),(6022,5.5),(6422,7),(6736,7),(6530,6),(6566,5.5),(6486,7),(6509,7),(6348,5.5),(6563,5.5),(6507,5.2)):
    of=R[i][7];l=C[i][4];si['ox'].append([i,l[0],l[1],0,w,[osa(i,of).ravel().tolist()]]);n+=1
# ulice nad podchodem u (−548,−321): 8,3 m, osa podle ortofota
l=C[2298][4];ZZ=[-280,-296,-311,-316,-326,-340,-350,-359,-368,-377];OF=[-.3,-.2,.5,.8,.6,.4,.7,1.5,1.6,1.4];o=osa(2298,lambda x,z,t:float(np.interp(-z,[-q for q in ZZ],OF)) if x<-494 else 1.4,3);k=int(np.argmin(np.hypot(o[:,0]+490,o[:,1]+376)))
si['ox'].append([2298,l[0],l[1],0,8.3,[o[:k+1].ravel().tolist()]]);json.dump({'k':o[k:].ravel().tolist()},open('ox2298.json','w'));print(o[k:].tolist(),[ (a,b) for a,b in o.tolist() if -562<a<-538])
json.dump(si,open(Z,'w'),separators=(',',':'));print('ulic',n+1,len(si['ox']))
