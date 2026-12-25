import json,sys,numpy as np,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';o,nm,fl,w=json.loads(json.loads(open(S+sys.argv[1]).read()[5:]));a=np.array(o).reshape(-1,7)
for k,n in((1,'ulice'),(2,'příjezdy'),(3,'chodníky')):
    b=np.abs(a[a[:,1]==k][:,4])/10;print(n,len(b)*5//1000,'km',{t:round((b>t).mean()*100,1) for t in(2.5,3.5,5,8,12)},'p99',np.percentile(b,99).round(1),'max',b.max())
g=collections.defaultdict(list)
for r in a[(np.abs(a[:,4])>50)&(a[:,1]==1)]:g[(r[0])].append(r)
L=sorted(g.items(),key=lambda e:-sum(abs(r[4]) for r in e[1]))[:int(sys.argv[2])]
for q,R in L:
    m=max(R,key=lambda r:abs(r[4]));print(q,nm[q],'šířka',w[q],fl[q],len(R)*5,'m, nejvíc',m[4]/10,'% v',m[2],m[3])
np.save(S+'pric.npy',a)
