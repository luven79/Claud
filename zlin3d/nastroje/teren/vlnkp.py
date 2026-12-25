import json,sys,numpy as np
n,o=json.loads(json.loads(open(sys.argv[1]).read().strip()[5:]));a=np.array(o).reshape(-1,5)
for c,m in enumerate(('ulice','příjezdy','chodníky')):q=a[a[:,0]==c,3];print(m,n[c],'m; krátké hrboly na 4 m: >5 cm %.2f %%, >8 cm %.2f %%, >15 cm %.2f %%'%tuple((q>v).sum()/n[c]/3*100 for v in(50,80,150)))
q=a[a[:,3]>80];c={}
for r in q:c.setdefault((r[1]//40,r[2]//40),[]).append(r)
print([(int(np.mean([r[1] for r in v])),int(np.mean([r[2] for r in v])),len(v),int(max(r[3] for r in v)/10)) for v in sorted(c.values(),key=lambda v:-sum(min(r[3],300) for r in v))[:24]])
np.save(sys.argv[1][:-4]+'.npy',a)
