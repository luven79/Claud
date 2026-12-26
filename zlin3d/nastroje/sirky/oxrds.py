"""Osy chodníků opravené podle ortofota (klíč ox) přenese do vstupu výpočtu terénu rds2.txt (z rds2_64.txt = stav před opravou)."""
import json,math,os,shutil
if not os.path.exists('rds2_64.txt'):shutil.copy('rds2.txt','rds2_64.txt')
R,ZB,PP=json.loads(json.loads(open('rds2_64.txt').read()[5:]));S=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['ox'];t=open('cst63.txt').read();t=t[t.index('['):] if t[0]!='[' else t
C=json.loads(json.loads(open('cst63.txt').read()[5:]));C={c[0]:c for c in C};m={}
for k,r in enumerate(R):
    l=r[2];m.setdefault((round(l[0]),round(l[1])),[]).append(k)
out=set();add=[];nf=0
PODCH=set()   # podchod: dno a schody dělá zóna terénu v index.html, do výpočtu nepatří
for q in S:
    if q[0] in PODCH:q=q[:5]+[[]]
    o=C[q[0]][4];f=None
    for dx in(-1,0,1):
        for dz in(-1,0,1):
            for k in m.get((round(o[0])+dx,round(o[1])+dz),[]):
                l=R[k][2]
                if math.hypot(l[0]-o[0],l[1]-o[1])<.6 and math.hypot(l[-2]-o[-2],l[-1]-o[-1])<.6:f=k
    if f is None:   # rozdělené nebo posunuté konce: kousky, jejichž všechny body leží na staré ose
        P=[(o[j],o[j+1]) for j in range(0,len(o),2)]
        def ds(x,z):
            d=9e9
            for (a,b),(c,e) in zip(P,P[1:]):
                u,v=c-a,e-b;w=max(0,min(1,((x-a)*u+(z-b)*v)/(u*u+v*v or 1)));d=min(d,math.hypot(a+u*w-x,b+v*w-z))
            return d
        bx=(min(p[0] for p in P)-3,max(p[0] for p in P)+3,min(p[1] for p in P)-3,max(p[1] for p in P)+3);K=[]
        for k,r in enumerate(R):
            l=r[2]
            if r[0]!=0 or not all(bx[0]<l[j]<bx[1] and bx[2]<l[j+1]<bx[3] for j in range(0,len(l),2)):continue
            D=[ds(l[j],l[j+1]) for j in range(0,len(l),2)]
            if sum(d<1.3 for d in D)>=.9*len(D):K.append(k)
        if not K:nf+=1;print('nenalezeno',q[0],o[:2]);add+=[[0,q[4] or C[q[0]][2],s] for s in q[5] if len(s)>3];continue
        print(q[0],'kousky',len(K));out|=set(K);f=K[0];add+=[[0,q[4] or C[q[0]][2],s] for s in q[5] if len(s)>3];continue
    out.add(f);add+=[[R[f][0],q[4] or R[f][1],s] for s in q[5] if len(s)>3]
cl=[R[k][0] for k in out];print('nahrazeno',len(out),'nenalezeno',nf,'nových úseků',len(add),'třídy',{c:cl.count(c) for c in set(cl)})
add.append([max(set(cl),key=cl.count),4.8,[-384.4,68.6,-379.3,81.1]])
R=[r for k,r in enumerate(R) if k not in out]+add
open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
