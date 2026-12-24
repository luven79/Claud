import json,math
S='/tmp/claude-0/s/296628641854/scratchpad/sola/';V=json.load(open(S+'vid.json'));by={}
for v in V:by.setdefault(v[0],[]).append(v)
O=sorted(by);assert len(O)==405,len(O);Z=set();dale=[]
ALL=[6,7,17,20,22,32,49,53,95,102,103,108,150,162,181,187,189,203,213,225,270,286,300,304,310,311,320,321,325,327,344,345,347,349,360,383,393,394,397]
for n in ALL:Z|={(O[n],v[1]) for v in by[O[n]]}
K='''1540,115 1190,303 1230,275 1212,300 1508,328 277,443 835,722 1167,646 1700,737 1806,695 320,868 496,1132 1213,1085 840,1285 643,1511 825,1503 108,1724 1200,1722 628,1920 1407,1844 1736,1904
410,305 840,310 872,292 1246,316 73,920 1203,912 1400,888 492,1021 532,1033 532,1050 398,1103 508,1138 438,1110 975,1078 1408,1027 1426,1080 1742,1070 1843,1318 1563,1515 615,1612 638,1603 643,1630 833,1695 900,1678 1060,1655 1607,1630 487,1905 434,1934 864,1907 1257,1915
1543,113 490,655 1758,915 1012,1049 1180,1305 848,1725
320,123 410,62 520,118 462,265 443,512 1650,457 116,606 70,745 72,620 412,722 660,698 690,693 98,912 262,818 462,1097 622,1092 683,1125 817,1042 1010,1508 278,1880'''.split('\n')
for sh,row in enumerate(K):
    for t in row.split():
        x,y=(float(v)*1900/1870 for v in t.split(','));c,r=int(x//190),int(y//202);n=sh*100+r*10+c;Q=by[O[n]];cx=(min(e[2] for e in Q)+max(e[2] for e in Q))/2;cz=(min(e[3] for e in Q)+max(e[3] for e in Q))/2
        hw=min(34,max(9,max(max(e[2] for e in Q)-min(e[2] for e in Q),max(e[3] for e in Q)-min(e[3] for e in Q))/2+6));X=(x-c*190)/186*2*hw-hw+cx;Y=(y-r*202)/186*2*hw-hw+cz
        b=min(Q,key=lambda e:math.hypot(e[2]-X,e[3]-Y));d=math.hypot(b[2]-X,b[3]-Y)
        if d>2.5:dale.append((n,t,round(d,1)));continue
        Z.add((b[0],b[1]))
json.dump(sorted(Z),open(S+'zak.json','w'));print(len(Z),'daleko',dale)
# spojení: ruční základ + dorostlé řady podobné šířky
B=json.load(open(S+'rbase.json'));G=json.load(open(S+'rgrow.json'));cnt={};keep={}
for e in B:
    k=cnt.get(e[0],0);cnt[e[0]]=k+1
    if (e[0],k) not in Z:keep.setdefault(e[0],[]).append(e)
N=0;bad=set(O[n] for n in ALL if n not in(270,286,345))|{O[n] for n in(8,16,18,19,23,36,39,82,85,95,104,112,114,127,142,152,157,169,178,183,184,186,193,194,199,226,230,242,302,308,322,324,328,329,330,333,336,337,338,339,341,365,390)}
for e in G:
    if e[0] in bad:continue
    K_=keep.get(e[0]);
    if K_:
        s=[min(k[3],k[4]) for k in K_];w=min(e[3],e[4])
        if not any(.7*v<w<1.35*v for v in s) or max(e[3],e[4])<2.2:continue
        if min(math.hypot(e[1]-k[1],e[2]-k[2]) for k in K_)>16:continue
    B.append(e);N+=1
json.dump(B,open(S+'rsel.json','w'));print('dorostlých',N)
