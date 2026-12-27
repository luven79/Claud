"""Oprava poloh z r67: výřez ortofota měl na jihu dlaždice 250 m snímek až o 1,75 m jižněji. Auta, pruhy stání a přeložené chodníky zpět na sever. Vždy z verze 1a24dc1 / zaloha68b."""
import json,subprocess,numpy as np
from scipy.spatial import cKDTree
Z='/home/user/Claud/zlin3d/';dz=lambda z:.007/1.007*(np.asarray(z)%250)
g=lambda c,f:json.loads(subprocess.run(['git','-C','/home/user/Claud','show',f'{c}:zlin3d/{f}'],capture_output=True).stdout)
A,B=[np.array(g(c,'zlin_auta.json')['a'],float).reshape(-1,4) for c in('6859ec2','1a24dc1')]
d,_=cKDTree(A[:,:2]).query(B[:,:2]);m=d>.05;N=B.copy();N[m,1]=np.round((B[m,1]/10-dz(B[m,1]/10))*10);J=g('1a24dc1','zlin_auta.json');J['a']=N.astype(int).ravel().tolist();json.dump(J,open(Z+'zlin_auta.json','w'),separators=(',',':'))
print('aut posunuto',m.sum(),'průměr',(np.abs(N-B)[m,1]/10).mean().round(2))
S0,S1=g('6859ec2','zlin_sirky.json'),g('1a24dc1','zlin_sirky.json');S=json.load(open(Z+'zlin_sirky.json'))
o={json.dumps(q) for q in S0['pp']};n=0
for q in S['pp']:
    if json.dumps(q) in o:continue
    p=np.array(q[1]).reshape(-1,2);p[:,1]-=dz(p[:,1].mean());q[1]=np.round(p,2).ravel().tolist();n+=1
print('stání',n)
D=json.load(open(Z+'zlin.json'))['r'];C6=json.loads(json.loads(open('cst_66.txt').read()[5:]));o={json.dumps(e) for e in S0['ox']};r7={json.dumps(e) for e in S1['ox']};n=0
R,ZB,PP=json.loads(json.loads(open('rds2.txt').read()[5:]))
for e in S['ox']:
    if json.dumps(e) in o or json.dumps(e) not in r7 or not e[5]:continue
    old=next((x for x in S0['ox'] if x[0]==e[0]),None);L=[old[5]] if old and old[5] else [[D[e[0]][3] if e[0]<len(D) else min(C6,key=lambda c:abs(c[4][0]-e[1])+abs(c[4][1]-e[2]))[4]]];P=np.vstack([np.array(l,float).reshape(-1,2) for l in L[0]]);H=np.vstack([np.linspace(a,b,max(2,int(np.hypot(*(b-a))*4))) for a,b in zip(P,P[1:])]);T=cKDTree(H);c=0
    for k,l in enumerate(e[5]):
        p=np.array(l,float).reshape(-1,2);w=np.clip(T.query(p)[0]/.6,0,1);q=p.copy();q[:,1]-=dz(p[:,1])*w;c+=(w>.1).sum();e[5][k]=np.round(q,2).ravel().tolist()
        for r in R:
            if len(r[2])==len(l) and abs(r[2][0]-l[0])+abs(r[2][1]-l[1])+abs(r[2][-1]-l[-1])<.1:r[2]=e[5][k]
    n+=1;print(e[0],c,end='; ')
print('\ncest',n);json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
# auta v r67 vyřazená omylem (autobn.py/autbk.py, prohlédnuto okem): prvních 264 náhledů bez stínů a střech
Q=np.load('autbk.npy')[:264];x={51,53,66,108,165,166,167,170,175,191,203,211,224,230,234,238,239,249,255,263}
O=np.array(g('6859ec2','zlin_auta.json')['a'],float).reshape(-1,4);J=json.load(open(Z+'zlin_auta.json'))
for i,q in enumerate(Q):
    if i not in x:J['a']+=[int(round(q[0]*10)),int(round(q[1]*10)),int(round(q[2]%180)),int(O[int(q[4]),3])]
json.dump(J,open(Z+'zlin_auta.json','w'),separators=(',',':'));print('aut celkem',len(J['a'])//4)
