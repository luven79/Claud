import json,numpy as np
exec(open('/tmp/claude-0/s/296628641854/scratchpad/hriste.py').read().split("hsv=lambda")[0])
_ins=ins
def ins(r,n=1):
    if n:return _ins(r,n)
    e=nd.binary_erosion;nd.binary_erosion=lambda m,iterations:m
    try:return _ins(r,0)
    finally:nd.binary_erosion=e
from collections import Counter
print(Counter(g[0] for g in D['g']).most_common(40))
o=[]
for q,g in enumerate(D['g']):
    if g[0]!='playground':continue
    a=ins(g[1][0],0)
    if a is None or a[1].sum()<4:continue
    s,m=a;c=O[s][m];h=H[s][m];gr=2*c[:,1]-c[:,0]-c[:,2];gm=(gr>8);sand=(c[:,0]-c[:,2]>22)&~gm;r=g[1][0]
    o.append((q,round(sum(r[::2])/(len(r)//2)),round(sum(r[1::2])/(len(r)//2)),int(m.sum()*4),round(float(gm.mean()),2),round(float(sand.mean()),2)))
print(len(o));print(np.histogram([e[4] for e in o],bins=[0,.2,.4,.6,.8,1.01])[0]);json.dump([[max(e[3],200),e[1],e[2],e[0]] for e in o],open('okl.json','w'));print(o)
