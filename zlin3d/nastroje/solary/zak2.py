# druhé vyřazení klikem do listů -> sola/zak2.json (střed plochy v souřadnicích ortofota)
import json,math
S='/tmp/claude-0/s/296628641854/scratchpad/sola/';V=json.load(open(S+'vid.json'));by={}
for v in V:by.setdefault(v[0],[]).append(v)
O=sorted(by);Z=[];dale=[]
K=[(1900/1870,'1573,68 1645,42 630,290 630,725 1562,532 611,698 641,728 1180,646 1222,664 1245,702 1345,640 1348,743 1425,934 507,1083 1555,1263 858,1523 835,1723 1140,1657 101,1846 1360,1893 1424,1867 836,1690 654,447 1138,120 1281,63 1723,658'),
(1900/1870,'1070,263 1045,255 1057,275 878,290 70,507 1400,688 607,712 677,1090 240,1265 461,1267 998,1248 1375,1250 828,1432 812,1460 280,1912 1450,1885 108,1053 1613,1322 838,1912'),
(1900/1870,'992,460 1057,720 618,668 1792,650 868,103 663,1040 92,1250 852,1245 798,1276 1750,1287 1798,1268 435,910 457,886 500,1675 837,1682 648,490 628,1880 1834,1874 1787,1020 636,1112 1270,1683'),
(1.0,'332,703 1804,653 60,870 1413,1080 472,1304 1388,1285 1456,1325 465,909 662,496 1230,92 1232,1304 283,1304 1600,33 1624,152')]
for sh,(m,row) in enumerate(K):
    for t in row.split():
        x,y=(float(v)*m for v in t.split(','));c,r=int(x//190),int(y//202);n=sh*100+r*10+c
        if n>=len(O):dale.append(t);continue
        Q=by[O[n]];cx=(min(e[2] for e in Q)+max(e[2] for e in Q))/2;cz=(min(e[3] for e in Q)+max(e[3] for e in Q))/2
        hw=min(34,max(9,max(max(e[2] for e in Q)-min(e[2] for e in Q),max(e[3] for e in Q)-min(e[3] for e in Q))/2+6));X=(x-c*190)/186*2*hw-hw+cx;Y=(y-r*202)/186*2*hw-hw+cz
        b=min(Q,key=lambda e:math.hypot(e[2]-X,e[3]-Y));d=math.hypot(b[2]-X,b[3]-Y)
        if d>2.2:dale.append((n,t,round(d,1)));continue
        Z.append([b[2],b[3]])
json.dump(Z,open(S+'zak2.json','w'));print(len(Z),'daleko',dale)
