# zbylé odchylky: konstantní posun (malý rozptyl) × jiný tvar
import json,numpy as np,collections
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];sl=set(json.load(open('slozi.json')));S='/tmp/claude-0/s/296628641854/scratchpad/'
GW=np.hstack([np.load('mal/dmr2w.npy')-224.4413,ns['G']])
j=json.loads(open('strv3_53.txt').read()[5:]);j=json.loads(j) if isinstance(j,str) else j
M={m[0]:m for m in json.load(open('strd_po.json'))};O=[]
for i,st,l in j[1]:
    if i in sl or i not in M:continue
    a=np.array(l,float).reshape(-1,3);P=a[:,:2]+.5;y=a[:,2]/10;v=np.asarray(dsm(P[:,0],P[:,1]),float);g=GW[np.clip(((P[:,1]+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((P[:,0]+7250)/2).astype(int),0,GW.shape[1]-1)]
    ok=np.isfinite(v)&(v-g>1.5)
    if ok.sum()<25 or ok.mean()<.6:continue
    d=(y-v)[ok];m=float(np.median(d));s=float(np.median(abs(d-m)));O.append((i,st,len(y),round(m,2),round(s,2),round(float(np.percentile(v[ok],90)-np.percentile(v[ok],10)),2),M[i][3] and M[i][3]['t'],int(M[i][6]>=0),round(P[:,0].mean()),round(P[:,1].mean()),round(float(np.median((v-g)[ok])),1)))
json.dump(O,open('posun.json','w'))
q=[o for o in O if abs(o[3])>.6 or o[4]>.7];print(len(O),len(q))
c=[o for o in q if abs(o[3])>.6 and o[4]<.35];print('jen posun',len(c),collections.Counter((o[1],o[6],o[3]>0) for o in c).most_common(24))
t=[o for o in q if o not in c];print('tvar',len(t),collections.Counter((o[1],o[6]) for o in t).most_common(20))
import random;random.seed(3)
for st in('panelak','brick','house'):
    L=[o for o in c if o[1]==st];print(st,random.sample(L,min(9,len(L))))
