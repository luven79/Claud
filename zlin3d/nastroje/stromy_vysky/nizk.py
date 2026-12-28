import json,numpy as np
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
d,_=r('mal_d.txt');D={q[0]:q for q in d};F={q[0]:q for q in r('malo.txt')};G=np.load('t5/G0.npy',mmap_mode='r')
S={q[0] for q in json.load(open('vyb_ok.json'))}-{23422,23423,35644,35645,5657}|{21844,16928,14017,21748,22084,5724,35922,35675,29812,21750,13997,23325,20003,22429,11210,5620,30589,1619,5642,12622,12810,5687,2262,23433,22369,38115,16929,13392,23213,8779,36153,29845,12073,5719,2272,31875}
N=[];p=[]
for i in sorted(S):
    q=D[i];A,h,s,kd=q[3],q[5],q[4],q[6];fl=F[i][2] if i in F else 0
    dum=s in('house','brick','obec','panel','rk3') and A>=45
    n=2.5 if A<=22 else 2.7 if A<=40 else 3 if A<=60 else (4.2 if dum else 3) if A<=100 else 5.4 if dum else 3.5
    if fl and fl>=2 and A>40:n=max(n,min(3*fl,h))
    if h-n<1.2:continue
    N+=[i,round(q[1]),round(q[2]),round(n*10)];p.append((i,A,s,h,n))
print(len(p),max(p,key=lambda t:t[1]),[t for t in p if t[1]>70])
P='/home/user/Claud/zlin3d/zlin_doplnky.json';J=json.load(open(P));raw=open(P).read();J['nz']=N
sep=(',',':') if '", "' not in raw[:2000] and ', ' not in raw[:300] else (', ',': ');json.dump(J,open(P,'w'),separators=sep,ensure_ascii=False);print(len(raw),len(open(P).read()))
