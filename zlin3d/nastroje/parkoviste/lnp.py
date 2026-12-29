import json,collections,subprocess
t=open('ln.txt').read()[5:];v=json.loads(t);v=json.loads(v) if isinstance(v,str) else v
c=collections.OrderedDict()
for i in range(0,len(v),10):c.setdefault((v[i],v[i+1]),[]).append(v[i+2:i+10])
json.dump([[k,q] for k,q in c.items()],open('lnl.json','w'));o=[]
for n,(k,q) in enumerate(c.items()):
    x=sum(a[0] for a in q)/len(q);z=sum(a[1] for a in q)/len(q);r=max(max(abs(a[0]-x),abs(a[1]-z)) for a in q)+10;o.append((x,z,r));print(n,k,len(q),round(x),round(z),round(r))
json.dump(o,open('lno.json','w'))
