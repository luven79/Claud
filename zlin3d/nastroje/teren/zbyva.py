import json,numpy as np,sys
from scipy.spatial import cKDTree
o,nm,fl,w=json.loads(json.loads(open(f'pric_{sys.argv[1]}.txt').read()[5:]));a=np.array(o).reshape(-1,7)
R,ZB,PP=json.loads(json.loads(open('rds2.txt').read()[5:]));Z='/home/user/Claud/zlin3d/'
W=json.load(open(Z+'zlin_zdi.json'))['w'];L=[]
G=json.loads(json.loads(open('gps.txt').read()[5:])) if __import__('os').path.exists('gps.txt') else []
for l in [q[0] for q in W]+G:
    p=np.array(l,float).reshape(-1,2)
    for q,r in zip(p,p[1:]):L.append(q+(r-q)*np.linspace(0,1,int(np.hypot(*(r-q))/.5)+2)[:,None])
t=cKDTree(np.vstack(L));M=json.loads(json.loads(open('mosty.txt').read()[5:])) if __import__('os').path.exists('mosty.txt') else []
bm=[];
for l in M:
    p=np.array(l,float).reshape(-1,2)
    for q,r in zip(p,p[1:]):bm.append(q+(r-q)*np.linspace(0,1,int(np.hypot(*(r-q)))+2)[:,None])
mt=cKDTree(np.vstack(bm)) if bm else None
dz=t.query(a[:,2:4])[0];pa=np.zeros(len(a),bool)
for x0,z0,x1,z1 in PP:pa|=(a[:,2]>x0)&(a[:,2]<x1)&(a[:,3]>z0)&(a[:,3]<z1)
mo=(mt.query(a[:,2:4])[0]<10) if mt else np.zeros(len(a),bool);s=abs(a[:,4])/10
_m=json.load(open(Z+'zlin_mosty.json'));_b=[q+(r-q)*np.linspace(0,1,int(np.hypot(*(r-q)))+2)[:,None] for e in _m['b'] for p in [np.array(e[4],float).reshape(-1,2)] for q,r in zip(p,p[1:])];mo|=cKDTree(np.vstack(_b)).query(a[:,2:4])[0]<6
for k,n in((1,'ulice'),(2,'příjezdy'),(3,'chodníky')):
    q=a[:,1]==k;f=q&(s>5);r=f&~(dz<3)&~pa&~mo;print(n,'>5 %',f.sum()*5,'m | u zdi',(f&(dz<3)).sum()*5,'ruční plochy',(f&pa).sum()*5,'mosty',(f&mo).sum()*5,'| zbývá',r.sum()*5,'m =',round(r.sum()/q.sum()*100,2),'%, >8 %',(r&(s>8)).sum()*5,'m')
np.save('zbyva.npy',a[(s>4.2)&~(dz<3)&~pa&~mo]);np.save('rucni.npy',a[(s>5)&pa])

D=json.load(open(Z+'zlin_zdi.json'));d5=np.array(D['d']).reshape(-1,2)+[376,0];S5={(i,j) for i,j in d5.tolist()};b=np.load('zbyva.npy');c=np.c_[(b[:,2]+7260)//10,(b[:,3]+6800)//10].astype(int);u=np.unique(c,axis=0)
q=np.array([e for e in u.tolist() if tuple(e) in S5]);old=np.load('sik10.npy') if __import__('os').path.exists('sik10.npy') else np.zeros((0,2),int);q=np.unique(np.vstack([old,q]),axis=0);np.save('sik10_n.npy',q);np.save('sikme2_n.npy',b[:,2:4].astype(float));print('buněk 1 m návrh',len(q),'z buněk',len(u))
