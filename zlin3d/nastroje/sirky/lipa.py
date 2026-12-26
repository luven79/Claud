import json,numpy as np,re
from shapely.geometry import Polygon,LineString,box
N=[3723,607.9,3733,606.3,3738,604,3741.5,600,3742.2,598.6,3761.8,598.6,3762.5,600.5,3765,603.7,3769,607,3772,608.3,3779,609.5,3809,612.5,3838,615.5,3872,619.6]
S=[3872,623.5,3838,619.5,3800,616,3760,613,3723,611.5]
Q=Polygon(np.array(N+S).reshape(-1,2))
f=lambda g:[round(v,1) for p in g.simplify(.08).exterior.coords[:-1] for v in p]
Z=Q.buffer(.5,join_style=2);A=Q.buffer(-.3,join_style=2)
W=[]
for cut in(box(3700,590,3743.4,640),box(3757.8,590,3900,640)):
    L=LineString(np.array(N).reshape(-1,2)[(0 if cut.bounds[0]<3750 else 4):(5 if cut.bounds[0]<3750 else None)])
    # čára zdi: 0,6 m dovnitř
    o=L.offset_curve(.1);o=L.offset_curve(-.1) if Q.contains(o.interpolate(.5,True)) else o
    o=o.intersection(cut);W.append([round(v,1) for p in o.simplify(.08).coords for v in p])
J=dict(r=f(Z),w=W,a=f(A));json.dump(J,open('lipa.json','w'));print(J)
