# ruční doplnění: pruhy vyřazené kvůli kolonám a stínu + Mostní ulice (obkresleno z ortofota: x=-650+px/14, z=540+py/14)
import json,numpy as np
Zf='/home/user/Claud/zlin3d/';J=json.load(open(Zf+'zlin_sirky.json'));A=json.load(open('asfo.json'));C=json.loads(json.loads(open('cst2.txt').read()[5:]));cl={c[0]:c[1] for c in C}
AV=[a for a in J['av'] if len(a)==2]
def st(a):r=np.array(a[1]).reshape(-1,2);return r.mean(0)
AV=[a for a in AV if np.hypot(*(st(a)-[287,-493]))>12]          # plocha přes opěru mostu
ma={tuple(np.round(a[1][:6],1)) for a in AV}
for i in(970,1112,998,1064,1162,969,971,863,862,797,1067,944,1041,1156,795):
    a=A[i]
    if tuple(np.round(a[4][:6],1)) not in ma:AV.append([cl[a[0]],a[4]])
px=lambda L:np.round(np.array(L,float).reshape(-1,2)/14+[-650,540],2)
N=[0,960,100,885,225,798,268,772,470,574,600,447,690,350,740,300,803,264,1000,205,1210,137,1240,122,1320,120,1400,62,1425,62,1420,515,1345,515,1335,470,1300,437,1232,425,1150,428,1060,450,950,482,880,522,815,574,750,612,435,905,412,950,380,988,300,1060,240,1090,0,1190]
P=px(N);AV=[a for a in AV if not(np.hypot(*(st(a)-[-590,585]))<45)];AV.append(['residential',P.ravel().tolist()]);
RUC=[('primary',[2768.2,494.1,2772.1,493.4,2790.7,500.6,2806.8,509.2,2806,511.5,2803.2,514.2,2795.7,510.7,2786,505.5,2778.2,501.3]),
 ('primary',[2023.9,153.1,2027,153.3,2036,154.1,2045,154.9,2045,157.5,2043.6,159.3,2026.5,158.1,2024,156]),
 ('primary',json.load(open('lipa.json'))['a'])]
AV=[a for a in AV if not(np.hypot(*(st(a)-[3774,609]))<6 and len(a[1])>30) and not any(len(a[1])==len(r) and np.hypot(*(st(a)-st((0,r))))<1 for _,r in RUC)]+[[c,r] for c,r in RUC];J['av']=AV;open(Zf+'zlin_sirky.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('ploch',len(AV))
# značení
Q=json.load(open(Zf+'zlin_znaceni.json'));o=json.load(open('zaloha65/zlin_znaceni_cara.json')) if __import__('os').path.exists('zaloha65/zlin_znaceni_cara.json') else None
if o is None:json.dump(Q,open('zaloha65/zlin_znaceni_cara.json','w'),separators=(',',':'),ensure_ascii=False)
else:Q=o
def car(w,L):p=np.round(px(L)*20).astype(int);Q['l'].append([w,*p[0].tolist(),*np.diff(p,axis=0).ravel().tolist()])
def prer(w,L,d,m,s0=0):
    p=px(L);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];t=s0
    while t+d<s[-1]:
        q=np.round(np.c_[np.interp([t,t+d],s,p[:,0]),np.interp([t,t+d],s,p[:,1])]*20).astype(int);Q['l'].append([w,*q[0].tolist(),*(q[1]-q[0]).tolist()]);t+=d+m
prer(12,[290,810,470,640,600,515,690,455,800,395,900,345,1000,300,1100,270],3,3)          # dělicí čára severních pruhů
prer(25,[598,453,690,385,820,316],.75,.75)                                                  # okraj zálivu
prer(25,[725,578,800,543,880,517],.75,.75)
prer(12,[640,640,730,570,800,520,890,462],3,3);car(12,[912,445,980,410,1060,390,1168,370])   # odbočovací pruhy
q=px([1160,320,1172,422]);car(50,[1160,320,1172,422])                                          # stop čára
# přechody: pruhy ve směru jízdy
def pre(a,b,smer,L):
    a,b=px(a)[0],px(b)[0];n=int(np.hypot(*(b-a)));
    for k in range(n+1):
        c=a+(b-a)*k/n;Q['r']+=[int(round(c[0]*20)),int(round(c[1]*20)),int(L*20),50,int(round(smer*1000))]
pre([1272,125],[1272,250],0,4);pre([1272,322],[1272,425],0,4)
pre([252,790],[325,858],-.76,4);pre([345,878],[410,942],-.76,4)
# šipky a BUS cikcak se nekreslí, jen záliv
for L in([803,275,850,300,860,245,910,280,925,230,970,262,985,212,1030,248,1045,195,1090,230,1105,176,1150,212,1165,158,1215,180],[440,870,455,825,500,840,510,775,555,790,565,725,610,740,620,675,665,690,675,625,715,640]):car(12,L)
open(Zf+'zlin_znaceni.json','w').write(json.dumps(Q,separators=(',',':'),ensure_ascii=False))
M=json.load(open(Zf+'zlin_mosty.json'))
for b in M['b']:
    if b[0]=='Cecilka' and b[4][:2]==[3750.1,607.6]:b[4]=[3750.55,600.0]+b[4][2:];b[5]=b[5][4:];b[5][:15]=[0]*15;print('most Cecilka zkrácen');open(Zf+'zlin_mosty.json','w').write(json.dumps(M,separators=(',',':'),ensure_ascii=False))
