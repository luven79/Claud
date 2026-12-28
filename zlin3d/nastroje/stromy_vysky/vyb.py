import json,numpy as np
from scipy.spatial import cKDTree
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
Z=json.load(open('zrn.json'));NE={15817,33442,35630,37862,34834,17081,34641,20695,37617,35558,31549,38036,26614,26613,37857,37858,37859,37860,37861,37863,37864,15818,19273,34705,34889,16389,13969,34446, 8008,20257,34866,20792,31499,20266,34853,21133,16233,17474,31901,32065,33717,16746,35067,1130,20268,20725,34950,25021,22508,7792,35606,21036,35786,21454,20805,34671,22231,20519,1748,18413,36887,26560}
AN={23998,9964,23925,36481,12344,36244,37712,505,36243,23478,36212,21861,23543,23364,31768,3801,21609,37665,31493,36282}
ok=[q for q in Z if q[0] in AN or q[9]>=.07 and q[0] not in NE]
d,_=r('mal_d.txt');T=cKDTree([[q[1],q[2]] for q in d]);O=json.load(open('strm.json'));S={q[0] for q in ok};ex=[]
for q in O:
    i,e,g,rs,pt,st,y10,A,h,s,kd,x,z,fl,cs=q
    if i in S or s in('komin','kapl'):continue
    lim=6 if A<40 else 8 if A<70 else 1e9
    if h<lim:continue
    if any(np.hypot(d[k][1]-x,d[k][2]-z)<(A**.5+d[k][3]**.5)*.62+1 and d[k][5]>.75*h for k in T.query_ball_point([x,z],60) if d[k][0]!=i):continue
    ex.append([i,x,z,A,s,h,0,e,rs,rs])
json.dump(ok,open('vyb_ok.json','w'));ex.sort(key=lambda q:-q[5]/q[3]**.5);json.dump(ex,open('mal_c.json','w'));print(len(ok),len(ex))
