import re
from shapely.geometry import Polygon
s=open('r55.html').read()
# všechna dvojitá pole prstenců, kde druhý prstenec neleží v prvním
import json
seen=0
for m in re.finditer(r'(\w+)=(\[\[-?[\d.]+(?:,-?[\d.]+){5,}\](?:,\[-?[\d.]+(?:,-?[\d.]+){5,}\])+\])',s):
    R=[[float(v) for v in t.split(",") if v] for t in re.findall(r"\[([^\[\]]+)\]",m.group(2))];P=[Polygon(list(zip(r[::2],r[1::2]))).buffer(0) for r in R if len(r)%2==0]
    bad=[k for k in range(1,len(P)) if P[k].intersection(P[0]).area<.5*P[k].area]
    if bad:
        v=m.group(1);ln=s.count('\n',0,m.start())+1;tail=s[m.end():m.end()+2500];u=re.findall(r'roofPoly\([^;]{0,40}\b'+v+r'\b[^;]{0,40}',tail);print(ln,v,len(P),bad,[p.area for p in P][:4],u[:3])
