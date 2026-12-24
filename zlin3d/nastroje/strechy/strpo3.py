# vykreslená střecha proti laseru bod po bodu (mřížka 1 m), r52 × r53
import json,numpy as np
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];sl=set(json.load(open('slozi.json')))
GW=np.hstack([np.load('mal/dmr2w.npy')-224.4413,ns['G']])
def nac(v):
    j=json.loads(open(f'strv3_{v}.txt').read()[5:]);j=json.loads(j) if isinstance(j,str) else j;return {r[0]:(r[1],{(a,b):y/10 for a,b,y in zip(r[2][::3],r[2][1::3],r[2][2::3])}) for r in j[1]}
A,B=nac(52),nac(53);rod=json.load(open('strd_po.json'));dite={}
for m in rod:
    if m[6]>=0:dite.setdefault(m[6],[]).append(m[0])
O=[]
for i,(st,a) in A.items():
    b=dict(B[i][1]) if i in B else {}
    if i in sl:
        for d in dite.get(i,[]):
            for k,y in (B[d][1] if d in B else {}).items():b[k]=max(b.get(k,-99),y)
    K=[k for k in a if k in b]
    if len(K)<25:
        if i in sl:O.append((i,st,1,len(a),len(K),None,None,None,None,0,0))
        continue
    P=np.array(K,float)+.5;v=np.asarray(dsm(P[:,0],P[:,1]),float);g=GW[np.clip(((P[:,1]+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((P[:,0]+7250)/2).astype(int),0,GW.shape[1]-1)]
    ok=np.isfinite(v)&(v-g>1.5)
    if ok.sum()<25 or ok.mean()<.5:continue
    da=np.array([a[k] for k in K])[ok]-v[ok];db=np.array([b[k] for k in K])[ok]-v[ok]
    O.append((i,st,int(i in sl),len(a),len(b),*[round(float(q),2) for q in(np.median(da),np.median(abs(da)),np.median(db),np.median(abs(db)))],*(round(float(q)) for q in P.mean(0))))
json.dump(O,open('strpo3.json','w'));print('složené bez překryvu',[o for o in O if o[5] is None][:20])
for n,s in(('složené',1),('ostatní',0)):
    q=np.array([o[5:9] for o in O if o[2]==s and o[5] is not None]);print(n,len(q),'r52 posun',np.percentile(q[:,0],[10,50,90]).round(2),'chyba',np.percentile(q[:,1],[50,90]).round(2),'| r53 posun',np.percentile(q[:,2],[10,50,90]).round(2),'chyba',np.percentile(q[:,3],[50,90]).round(2),'>1 m:',int((q[:,1]>1).sum()),'→',int((q[:,3]>1).sum()))
print('zhoršené');[print(o) for o in sorted([o for o in O if o[5] is not None and o[8]>o[6]+.4],key=lambda o:o[6]-o[8])[:40]]
