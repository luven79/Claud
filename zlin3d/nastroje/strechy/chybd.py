"""chybd.py – místa, kde registr (původní půdorysy) i laser mají budovu, ale model nad nimi nemá žádný půdorys"""
import json,sys,numpy as np,cv2
sys.argv=['x'];exec(open('hra78.py').read().split("def rozhod")[0])
J=json.loads(open('ringy79.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
B=json.load(open(Z+'zlin.json'))['b'];DM=json.load(open(Z+'zlin_domy.json'));X0,Z0,W,H=-7260,-6805,11260,10010;s=2
ref=np.zeros((H*1,W*1),'u1');mod=np.zeros_like(ref)
px=lambda r:np.round((np.array(r,float).reshape(-1,2)-[X0,Z0])*16-8).astype(np.int32)
def fl(M,r,v=1):
    if len(r)>=6:cv2.fillPoly(M,[px(r)],v,shift=4)
n=0
for b in B:
    if len(b)>4 and b[4] and isinstance(b[4][0],list):fl(ref,b[4][0]);n+=1
for g in DM['n']:fl(ref,np.array(g[0])/10)
ZP=json.load(open(Z+'zlin_zapad.json'))
for g in ZP.get('b',[]):
    r=next((q for q in g if isinstance(q,list) and q),None)
    if r:fl(ref,r[0] if isinstance(r[0],list) else r)
m=0
for q in J:
    if q:fl(mod,q[0][0]);m+=1
print(n,'ref',m,'model')
D=(ref>0)&(cv2.dilate(mod,np.ones((3,3),'u1'))==0)
D=cv2.morphologyEx(D.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'))
N,L,ST,C=cv2.connectedComponentsWithStats(D,connectivity=4);O=[]
for k in range(1,N):
    if ST[k,4]<20:continue
    y,x=np.nonzero(L[ST[k,1]:ST[k,1]+ST[k,3],ST[k,0]:ST[k,0]+ST[k,2]]==k);x=x+ST[k,0]+X0+.5;y=y+ST[k,1]+Z0+.5
    h=dsm(x-.75,y+.35)-dmr(x,y);md=np.median(h)
    if md>2.2:O.append((ST[k,4],round(x.mean(),1),round(y.mean(),1),round(float(md),1),round(float((h>2.2).mean()),2)))
O.sort(reverse=True);print(len(O));print('\n'.join(map(str,O[:90])));json.dump([[float(v) for v in o] for o in O],open('chybd.json','w'))
