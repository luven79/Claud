import json,sys,numpy as np,collections
def L(f):a=json.loads(json.loads(open(f).read()[5:]));return np.array(a[0]).reshape(-1,7),a[1],a[3]
a,_,wa=L(sys.argv[1]);b,nm,wb=L(sys.argv[2]);A={(r[0],r[2],r[3]):r[4] for r in a};G=collections.defaultdict(list);n=0
for r in b:
    o=A.get((r[0],r[2],r[3]))
    if o is None:n+=1;continue
    if abs(r[4])>35 and abs(r[4])>abs(o)+10 and r[1]==1:G[r[0]].append((r[2],r[3],o/10,r[4]/10))
print('nových míst',n,'zhoršených',sum(map(len,G.values())),'šířka změněna',[(k,wa[k],wb[k]) for k in range(min(len(wa),len(wb))) if wa[k]!=wb[k]][:10])
for k,l in sorted(G.items(),key=lambda e:-len(e[1]))[:22]:print(k,nm[k],len(l),l[0],l[len(l)//2])
