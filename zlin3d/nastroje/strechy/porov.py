"""Výšky střech před a po na stejných bodech: porov.py STARÝ.pkl NOVÝ.txt [prahová změna]"""
import json,sys,pickle,numpy as np,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
A=pickle.load(open(S+sys.argv[1],'rb'));B=pickle.load(open(S+sys.argv[2],'rb'))
T=np.full((10010,11260),-9999,'i2')
for st,a in B.values():T[a[:,1]+6805,a[:,0]+7260]=np.maximum(T[a[:,1]+6805,a[:,0]+7260],a[:,2])
I=set(json.load(open(S+'castii.json')));cn=lambda d:float(np.minimum(abs(d),4).mean());R=[];oth=[]
for i,(st,a) in A.items():
    n=T[a[:,1]+6805,a[:,0]+7260];k=n>-9999
    if i not in I:
        if k.sum()>5 and abs((n-a[:,2])[k]).mean()>3:oth.append((i,st,round(float((n-a[:,2])[k].mean()/10),1)))
        continue
    v=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);k&=np.isfinite(v)
    if k.sum()<8:R.append([i,st,len(a),None,None,0]);continue
    d0=a[k,2]/10-v[k];d1=n[k]/10-v[k];R.append([i,st,len(a),round(cn(d0),2),round(cn(d1),2),round(float(np.median(d1)),2),int(a[:,0].mean()),int(a[:,1].mean())])
json.dump(R,open(S+'porov.json','w'));print('bez bodů',[r[:3] for r in R if r[3] is None][:10]);R=[r for r in R if r[3] is not None]
q=np.array([r[3:6] for r in R]);print(len(R),'chyba dřív/teď',q[:,:2].mean(0).round(2),'medián',np.median(q[:,:2],0),'horších',(q[:,1]>q[:,0]+.03).sum(),'málo lepších',(q[:,1]>.8*q[:,0]).sum())
for st in collections.Counter(r[1] for r in R).most_common(12):
    w=np.array([r[3:6] for r in R if r[1]==st[0]]);print(st,w[:,:2].mean(0).round(2),'posun p10/50/90',np.percentile(w[:,2],[10,50,90]).round(2))
print('jiné změněné',len(oth),oth[:20]);[print(st,sorted([r for r in R if r[1]==st and r[4]>1.2 and r[4]>.6*r[3]],key=lambda r:-r[4])[:14]) for st in('panelak','plain','shed','hbrick','bata','house')];print('nejhorší');[print(r) for r in sorted(R,key=lambda r:r[3]-r[4])[:40]]
