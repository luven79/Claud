import json,numpy as np,sys
from shapely.geometry import Polygon
from shapely.strtree import STRtree
N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n']
fd={int(k) for k in json.load(open('fotod.json'))}
G=[Polygon(np.array(q[0]).reshape(-1,2)/10).buffer(0) for q in N];T=STRtree(G);J={};used={}
o=np.load('dmr2.npy',mmap_mode='r')
order=sorted(range(len(N)),key=lambda i:G[i].area)
for i in order:
    A=G[i].area
    if A>48 or len(N[i])>6 or G[i].geom_type!='Polygon':continue
    b=None
    for j in T.query(G[i].buffer(.3)):
        if j==i or G[j].area<max(55,A*1.4) or len(N[j])>6 or N[j][1]!=1 or j in J or (j in fd and j!=2575) or G[j].geom_type!='Polygon':continue
        s=G[i].buffer(.3).intersection(G[j].exterior).length
        if s<.3*G[i].length:continue
        dy=(N[i][3]-N[j][3])/10;w9=min(np.hypot(*np.diff(np.array(G[j].minimum_rotated_rectangle.exterior.coords)[k:k+2],axis=0)[0]) for k in(0,1))
        if not -1.6<=dy<=(max(1.6,w9*N[j][4]+.6) if N[j][2]>1 else 1.6):continue
        u=G[i].buffer(.08,join_style=2).union(G[j].buffer(.08,join_style=2)).buffer(-.68,join_style=2).buffer(.6,join_style=2).simplify(.12)
        if u.geom_type!='Polygon' or u.interiors or u.area<(G[i].area+G[j].area)*.96:continue
        c=u.area/u.convex_hull.area;c0=G[j].area/G[j].convex_hull.area
        if c<.88 and c<c0-.02:continue        # přístavek, který dům jen rozčlení, zůstane samostatný
        if b is None or s>b[0]:b=(s,j,u,dy)
    if b:J[i]=b[1];G[b[1]]=b[2];used[b[1]]=used.get(b[1],0)+1
print('odštěpků',len(J),'domů',len(used))
import collections;fd={int(k) for k in json.load(open('fotod.json'))}
print('vyfocené:',[(j+14730,[i+14730 for i in J if J[i]==j]) for j in used if j in fd],'zmizelo by z FD',[i+14730 for i in J if i in fd])
json.dump({'pryc':sorted(int(i) for i in J),'rings':{int(j):[int(round(v*10)) for v in np.array(G[j].exterior.coords)[:-1].ravel()] for j in used}},open('odst.json','w'))
print(sum(1 for i in range(len(N)) if G[i].area<48),'malých celkem')

import shutil,os
src='/home/user/Claud/zlin3d/zlin_domy.json'
if '-zapis' in sys.argv[-1]:
    Q=json.load(open(src));O=json.load(open('odst.json'))
    for i in O['pryc']:Q['n'][i][2]=7
    for j,r in O['rings'].items():Q['n'][int(j)][0]=r
    json.dump(Q,open(src,'w'),separators=(',',':'));print('zapsáno')
