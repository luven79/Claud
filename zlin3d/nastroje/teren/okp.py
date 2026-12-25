import json,sys,collections
d=json.loads(json.loads(open(sys.argv[1]).read()[5:]));print({k:v[:2] for k,v in d[0].items() if v[1]});R=d[1];print('domu',len(R),'poli',sum(r[3] for r in R),'hloubka>.5:',sum(r[4]>.5 for r in R),'>1:',sum(r[4]>1 for r in R))
print(collections.Counter(r[1] for r in R).most_common(25))
for r in sorted(R,key=lambda r:-r[4])[:int(sys.argv[2]) if len(sys.argv)>2 else 15]:print(r)
