import pickle,numpy as np
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
A=pickle.load(open('strv4_69.pkl','rb'));B=pickle.load(open('strv4_69_r75.pkl','rb'))
key=lambda p:(len(p),int(p[:,0].astype(int).sum()),int(p[:,1].astype(int).sum()))
KB={}
for k,(s,p) in B.items():KB[key(np.asarray(p))]=(k,s,np.asarray(p))
same=ch=nw=0;R=[]
def err(p):
    x=p[:,0].astype(float);z=p[:,1].astype(float);y=p[:,2]/10.
    d=np.array([dsm(a+.5-.0,b+.5) for a,b in zip(x,z)],float);return float(np.nanmedian(abs(y-d)))
for k,(s,p) in A.items():
    p=np.asarray(p);q=KB.get(key(p))
    if q is None:nw+=1;R.append((k,s,len(p),p[:,:2].mean(0).round(),None,None));continue
    if np.abs(np.sort(p[:,2].astype(int))-np.sort(q[2][:,2].astype(int))).max()<=1:same+=1;continue
    ch+=1;R.append((k,s,len(p),p[:,:2].mean(0).round(),round(err(q[2]),2),round(err(p),2)))
print('stejné',same,'změněné',ch,'jiný půdorys',nw)
w=[r for r in R if r[4] is None or r[5]>r[4]+.15];print(len(w))
for r in w[:45]:print(*r)
