import json,math,collections
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
o=json.load(open('cerp/bat1.json'));B={x[0]:x for x in o};C=json.load(open('cerp/bat2.json'))
O=json.loads(json.loads(open('cerp/ring.txt').read()[5:]));RG={q[0]:q for q in O}
NON=[(-1045,-1444),(401,-883),(2782,723),(1107,785),(2085,569),(-1166,-1842),(1266,-955),(-1456,-1340),(-1349,-1353),(1190,-953),(-874,-593),(-272,-594),(26,-778),(-162,-1825),(694,295),(2094,1713),(-1238,-1789),(-1382,-1492),(-1251,-1295),(-1366,-961),(-792,-2175),(2759,1016),(-1958,1034),(819,742),(678,-517),(-1493,-1511),
(-1192,-1582),(1089,-961),(1195,761),(893,758),(-1371,-1575),(-834,-1453),(-1377,-1237),(-1956,1113),(-1967,958),(823,382),(846,639),(903,672),(-1702,-1562),(-1747,-1592),(-875,-1005),(-1131,-1771),(-832,-2307),(1268,-1622),(1300,-1584),(1391,-1551),(2432,1716),(2337,1701),(1632,654),(1902,345),(1508,-994)]
BLK=[(1988,222),(1278,-460),(907,-244),(1205,-391),(257,-175)]
RAD=[(401,-883),(-1166,-1842),(1266,-955),(1190,-953),(-874,-593),(-272,-594),(26,-778),(-1251,-1295)]
def cl(P):
    r=[]
    for c in C:
        x=sum(a[1] for a in c)/len(c);z=sum(a[2] for a in c)/len(c)
        for p in P:
            if abs(x-p[0])<2 and abs(z-p[1])<2:r.append((p,[a[0] for a in c]));break
    return r
non=set();blk=set()
for p,c in cl(NON):non|=set(c)
for p,c in cl(BLK):blk|=set(c)
print(len(cl(NON)),len(NON),len(cl(BLK)))
ex=[x[0] for x in o if x[5] and 1965<=x[5]<=2000 and x[3]>=85 and x[0] not in blk and x[0] not in non];non|=set(ex);print('navíc podle roku',len(ex))
T=json.load(open('cerp/tyd.json'));tall=[s for s in T[0] if s[8]==6 and s[5] and s[5]>=1955]
print('non',len(non),'blk',len(blk),'bytovky',len(tall))
Z=json.load(open('/home/user/Claud/zlin3d/zlin.json'));LN=[];LC=[]
for r in Z['r']:
    p=r[3]
    if len(p)>=4 and r[0] in('residential','tertiary','secondary','living_street','unclassified','service','primary'):LN.append(LineString([(p[k],p[k+1]) for k in range(0,len(p),2)]));LC.append((r[0],r[2]))
print(collections.Counter(c[0] for c in LC).most_common(6));LT=STRtree(LN)
allp=[Polygon([(q[1][k],q[1][k+1]) for k in range(0,len(q[1]),2)]).buffer(0) for q in O];AT=STRtree(allp)
R=[]
for p,c in cl(RAD):
    for i in c:
        if B[i][3]<75:continue
        r=RG[i][1];n=len(r)//2;P=Polygon([(r[2*k],r[2*k+1]) for k in range(n)]);best=None
        for k in range(n):
            a=(r[2*k],r[2*k+1]);b=(r[(2*k+2)%(2*n)],r[(2*k+3)%(2*n)]);L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L<3:continue
            nx,nz=(b[1]-a[1])/L,-(b[0]-a[0])/L;m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if P.contains(Point(m[0]+nx*.3,m[1]+nz*.3)):nx,nz=-nx,-nz
            q=Point(m[0]+nx*2,m[1]+nz*2)
            if any(allp[j].contains(q) for j in AT.query(q)):continue
            ray=LineString([(m[0]+nx*.5,m[1]+nz*.5),(m[0]+nx*45,m[1]+nz*45)]);d=99;w=None
            for j in LT.query(ray):
                if LN[j].intersects(ray):
                    e=LN[j].intersection(ray).distance(Point(m))
                    if e<d:d=e;w=LC[j]
            if best is None or d<best[0]:best=(d,nx,nz,w)
        R.append([i,B[i][1],B[i][2],best]);
    print(p,len(c),collections.Counter((round(math.degrees(math.atan2(x[3][1],-x[3][2])),-1),x[3][3] and x[3][3][0]) for x in R if x[0] in c).most_common(6))
json.dump(dict(non=sorted(non),blk=sorted(blk),tall=[s[0] for s in tall],R=R),open('cerp/rada0.json','w'))
