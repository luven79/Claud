"""Vykreslené střechy proti laseru, celé město: posun (medián), chyba tvaru a jejich seznam podle významu."""
import json,sys,numpy as np,collections
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
G0=np.load('t5/G0.npy')
import pickle;j=[0,[(i,st,l) for i,(st,l) in pickle.load(open(sys.argv[1],'rb')).items() if len(l)>=12]];O=[]
for i,st,l in j[1]:
    a=np.array(l,float).reshape(-1,3);P=a[:,:2]+.5;y=a[:,2]/10
    s=set(map(tuple,a[:,:2].astype(int)));c=np.array([all((x+p,z+q) in s for p in(-1,0,1) for q in(-1,0,1)) for x,z in a[:,:2].astype(int)])
    if c.sum()<12:c[:]=True
    P=P[c];y=y[c];v=np.asarray(dsm(P[:,0],P[:,1]),float);g=G0[np.clip(((P[:,1]+6800)/2).astype(int),0,G0.shape[0]-1),np.clip(((P[:,0]+7250)/2).astype(int),0,G0.shape[1]-1)]
    n=np.isfinite(v)
    if n.sum()<8:continue
    hi=n&(v-g>1.5);d=(y-v)[hi] if hi.sum()>5 else (y-v)[n];m=np.median(d);O.append([i,st,len(a),round(float(m),2),round(float(np.median(abs(d-m))),2),round(float(np.mean(abs(d)>1)),2),round(float(hi.sum()/n.sum()),2),round(float(np.median((v-g)[hi])) if hi.any() else 0,1),round(float(np.median(y-g)),1),round(float(P[:,0].mean()),1),round(float(P[:,1].mean()),1)])
json.dump(O,open(sys.argv[2],'w'))
A=np.array([o[3] for o in O]);w=np.array([o[5] for o in O]);h=np.array([o[6] for o in O]);print(len(O),'|posun|>0,5/1/2/3:',[(abs(A)>t).sum() for t in(.5,1,2,3)],'víc než třetina střechy mimo 1 m:',(w>.33).sum(),'bez laseru (<40 % plochy):',(h<.4).sum())
for lo,hi in((0,60),(60,150),(150,400),(400,1e9)):
    q=[o for o in O if lo<=o[2]<hi];print(lo,len(q),'mimo',sum(o[5]>.33 for o in q),'posun>1',sum(abs(o[3])>1 for o in q),'bez laseru',sum(o[6]<.4 for o in q))
q=sorted([o for o in O if o[6]>=.4],key=lambda o:-o[5]*o[2]*min(6,max(abs(o[3]),o[4],1)))
for o in q[:int(sys.argv[3])]:print(o)
