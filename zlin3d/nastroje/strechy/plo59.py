"""plo59.py: domy, které mají v modelu rovnou střechu, ale laser ji má členitou (rozpětí uvnitř půdorysu)"""
import json,pickle,sys,numpy as np
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load('t5/G0.npy');O=[]
for i,(st,l) in pickle.load(open(sys.argv[1],'rb')).items():
    a=np.array(l,float).reshape(-1,3)
    if len(a)<40:continue
    s=set(map(tuple,a[:,:2].astype(int)));c=np.array([all((x+p,z+q) in s for p in(-1,0,1) for q in(-1,0,1)) for x,z in a[:,:2].astype(int)])
    if c.sum()<20:continue
    P=a[c][:,:2]+.5;y=a[c][:,2]/10;v=np.asarray(dsm(P[:,0],P[:,1]),float);g=G0[np.clip(((P[:,1]+6800)/2).astype(int),0,G0.shape[0]-1),np.clip(((P[:,0]+7250)/2).astype(int),0,G0.shape[1]-1)]
    n=np.isfinite(v);v=v[n];y=y[n]
    if len(v)<20:continue
    pm=np.percentile(y,85)-np.percentile(y,15);pl=np.percentile(v,85)-np.percentile(v,15);e=np.mean(abs(y-v));e2=np.median(abs((y-v)-np.median(y-v)))
    O.append([i,st,len(a),round(pm,1),round(pl,1),round(float(e),2),round(float(e2),2),round(float(np.median(v-g[n])),1),round(P[:,0].mean()),round(P[:,1].mean())])
json.dump(O,open('plo59.json','w'))
q=[o for o in O if o[3]<.6 and o[4]>1.8];q.sort(key=lambda o:-o[2]*o[6]);print(len(O),len(q))
for o in q[:70]:print(o)
print([o for o in O if abs(o[8]-893)<14 and abs(o[9]-1845)<14])
q=[o for o in O if o[3]>=.6];q.sort(key=lambda o:-o[2]*o[6]);print('tvar jinak')
for o in q[:50]:print(o)
