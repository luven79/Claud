import json,math,numpy as np
R,ZB,PP=json.loads(json.loads(open('zaloha67/rds2.txt').read()[5:]));C=json.loads(json.loads(open('cst_66.txt').read()[5:]));N=json.load(open('chcar_new.json'))
print(len(R),len(ZB),len(PP),str(PP[:2])[:300],str(R[0])[:100])
P0=json.load(open('zaloha67/zlin_sirky.json'))['pp'];k=[i for i,p in enumerate(PP) if any(abs(p[1][0]-q[1][0])<.3 for q in P0[:5])] if PP and isinstance(PP[0][1],list) else None;print('pp v PP',k)
def dl(P,l):
    d=[]
    for x,z in zip(l[::2],l[1::2]):
        b=9e9
        for (a,q),(c,e) in zip(P,P[1:]):
            u,v=c-a,e-q;w=max(0,min(1,((x-a)*u+(z-q)*v)/(u*u+v*v or 1)));b=min(b,math.hypot(a+u*w-x,q+v*w-z))
        d.append(b)
    d.sort();return d[int(.9*(len(d)-1))]
bb=np.array([[min(r[2][::2]),max(r[2][::2]),min(r[2][1::2]),max(r[2][1::2])] for r in R]);out=set();add=[]
for n,pt in N.items():
    o=C[int(n)];l=o[4];P=list(zip(l[::2],l[1::2]));a=np.array(P);I=np.flatnonzero((bb[:,0]>a[:,0].min()-4)&(bb[:,1]<a[:,0].max()+4)&(bb[:,2]>a[:,1].min()-4)&(bb[:,3]<a[:,1].max()+4));K=[int(i) for i in I if R[i][0]==0 and (dl(P,R[i][2])<1.5 or math.hypot(R[i][2][0]-l[0],R[i][2][1]-l[1])<1 and math.hypot(R[i][2][-2]-l[-2],R[i][2][-1]-l[-1])<1)]
    if not K:print('nenalezeno',n,l[:2])
    out|=set(K);add.append([0,o[2],[v for q in pt for v in q]])
print('pryč',len(out),'nových',len(add));R=[r for i,r in enumerate(R) if i not in out]+add
open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
