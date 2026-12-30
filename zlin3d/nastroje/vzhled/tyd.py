exec(open('cerp/bat1.py').read().split("if __name__")[0])
import math
SR=[]
for q in O:
    p=P(q[1])
    if p is None or p.area<9 or q[2]!='house' or q[8]<10.8:continue
    b=None;m=0
    for k in T.query(p):
        w=p.intersection(G[k]).area
        if w>m:m=w;b=k
    a=A[b] if b is not None and m>.4*p.area else {}
    c=p.centroid;SR.append([q[0],round(c.x,1),round(c.y,1),round(p.area),q[8],rok(a) if a else None,a.get('druhkonstrukcekod'),a.get('pocetpodlazi'),a.get('zpusobvyuzitikod'),a.get('pocetbytu')])
SR.sort(key=lambda s:-s[4]*s[3]);print(len(SR))
print(collections.Counter(s[8] for s in SR))
B=[s for s in SR if s[8]==6 or (s[9] or 0)>3];print('bytové',len(B));
for s in B[:90]:print(s)
print('ostatní nad 40 m2');
for s in [s for s in SR if s not in B and s[3]>40][:70]:print(s)
json.dump([B,[s for s in SR if s not in B]],open('cerp/tyd.json','w'))
