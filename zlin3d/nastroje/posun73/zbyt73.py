import sys,numpy as np,pickle,json
import osy73s as O
from collections import defaultdict
R=defaultdict(list);W=defaultdict(list);X=[]
for k,(t,A,B) in O.D.items():
    p=O.P[k];g=np.isfinite(A);m=g.sum()
    if m<15:continue
    c='chodník' if p[1] in('footway','path','cycleway','pedestrian') else p[1];s=(A+B)[g]/2;w=(B-A)[g];R[c]+=list(np.abs(s));W[c]+=list(np.abs(w-(p[2] or 5)));X.append((abs(np.median(s))*min(L:=t[-1],100),k,p[1],round(float(np.median(s)),1),round(float(np.median(w)),1),p[2],[round(v) for v in O.geo(k,t[g])[0][m//2]]))
for c in R:print(c,len(R[c]),'posun p50/p80',np.percentile(R[c],[50,80]).round(2),'šířka p50/p80',np.percentile(W[c],[50,80]).round(2))
X.sort(reverse=True);print(*X[:15],sep='\n')
