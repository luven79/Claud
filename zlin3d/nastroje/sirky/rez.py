# příčné řezy ulic nad mapou povrchů: dva chodníky vedle sebe, úzké proužky, chodník ve vozovce
import numpy as np,sys
from svrl import *
M=Mapa(sys.argv[1]);P=json.loads(json.loads(open(sys.argv[2]).read()[5:]))
def mat(col,po):   # id materiálu podle otisku
    return [k+1 for k,l in enumerate(M.L) if l[3]==po and l[6] and l[6][2] and all(abs(a-b)<400 for a,b in zip(l[6][2],col))]
SW=[k for k in (mat([41310,39780,37230],-4)+mat([162,156,146],-2)+mat([48195,46410,43350],-4))]
CU=mat([179,176,168],0);RD=mat([22950,18870,12240],-4)+[k+1 for k,l in enumerate(M.L) if l[3] in(-8,-6)]+mat([20400,20910,21930],-4)
TE=[k+1 for k,l in enumerate(M.L) if l[4]=='TERÉN'];cls=np.zeros(65536,'u1');cls[SW]=2;cls[CU]=3;cls[RD]=1;cls[TE]=4;cls[cls==0]=5
print('chodník',SW,'obrubník',CU,'silnice',RD[:6],'terén',TE)
Q=[]
for i,c,w,n,l,zv,br in P:
    if br or c not in('residential','tertiary','primary','secondary','unclassified','service'):continue
    p=np.array(l).reshape(-1,2);w=w or 5;t=0
    for a,b in zip(p,p[1:]):
        L=np.hypot(*(b-a))
        if L<1:continue
        u=(b-a)/L
        for d in np.arange(1,L,2):
            q=a+u*d;Q+=[(q[0],q[1],-u[1],u[0],w/2,i),(q[0],q[1],u[1],-u[0],w/2,i)]
Q=np.array(Q);s=np.arange(0,16,.2);print(len(Q),'řezů')
def rez(Q):
    X=Q[:,0,None]+Q[:,2,None]*s;Z=Q[:,1,None]+Q[:,3,None]*s;return cls[M.body(X.ravel(),Z.ravel())].reshape(X.shape)
K=[(int((x+7260)//400),int((z+6800)//400)) for x,z in Q[:,:2]];o=np.lexsort(np.array(K).T);Q=Q[o];R=np.vstack([rez(Q[k:k+4000]) for k in range(0,len(Q),4000)])
S=[]
for q,r in zip(Q,R):
    # běhy
    e=np.flatnonzero(np.diff(r))+1;a=np.r_[0,e];b=np.r_[e,len(r)];t=r[a];n=(b-a)*.2;x=a*.2;f=[]
    lim=q[4]+8
    sw=[k for k in range(len(t)) if t[k]==2 and n[k]>=.6 and x[k]<lim]
    # zeď/dům ukončí
    st=next((k for k in range(len(t)) if t[k]==5 and n[k]>1 and x[k]>q[4]),len(t));sw=[k for k in sw if k<st]
    if len(sw)>1:
        g=sum(n[k] for k in range(sw[0]+1,sw[1]));cr=any(t[k]==1 and n[k]>2 for k in range(sw[0]+1,sw[1]))
        if not cr:f.append((1,g))
    for k in range(1,min(len(t)-1,st)):
        if t[k]==4 and n[k]<=.8 and t[k-1] in(1,2,3) and t[k+1] in(1,2,3) and x[k]<lim:f.append((2,n[k]))
    if any(t[k]==2 and x[k]<q[4]-.8 and n[k]>.4 for k in range(len(t))):f.append((3,0))
    if any(t[k]==4 and x[k]<q[4]-.5 for k in range(len(t))):f.append((4,0))
    if sw and n[sw[0]]>4.5:f.append((5,n[sw[0]]))
    for y,g in f:S.append((q[0],q[1],y,g,q[5],q[2],q[3]))
S=np.array(S);np.save('rez_S.npy',S);NM={1:'dva chodníky',2:'úzký proužek',3:'chodník ve vozovce',4:'terén ve vozovce',5:'široký chodník'}
for y in NM:
    m=S[:,2]==y;print(NM[y],m.sum()*2,'m',round(100*m.sum()/len(Q),2),'%',np.percentile(S[m,3],[10,50,90]).round(1) if m.any() else '')
    c={}
    for r in S[m]:c.setdefault((int(r[0]//40),int(r[1]//40)),[]).append(r)
    v=sorted(c.values(),key=lambda v:-len(v))[:14];print('  ',[(int(np.mean([r[0] for r in q])),int(np.mean([r[1] for r in q])),len(q)*2) for q in v])
