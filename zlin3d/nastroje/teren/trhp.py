import json,numpy as np,sys
n,o=json.loads(json.loads(open(sys.argv[1]).read().strip()[5:]));o=np.array(o).reshape(-1,5);print('hran',n,'trhlin >0,12 m',len(o),'>0,5',(o[:,2]>.5).sum(),'>2',(o[:,2]>2).sum())
c={}
for r in o:c.setdefault((r[0]//80,r[1]//80),[]).append(r)
for v in sorted(c.values(),key=lambda v:-sum(r[2] for r in v))[:30]:v=np.array(v);print(v[:,0].mean().round(),v[:,1].mean().round(),'hran',len(v),'max',v[:,2].max(),'typy',sorted({(int(a),int(b)) for a,b in v[:,3:]})[:6])
