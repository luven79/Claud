"""Ruční dorovnání po chodp68: zářez v 4310, zúžený 3978 u domu, proužky u obrubníku a střední pás."""
import json,numpy as np
from shapely.geometry import LineString,Point
from PIL import Image
Z='/home/user/Claud/zlin3d/';S=json.load(open(Z+'zlin_sirky.json'));D=json.load(open(Z+'zlin.json'))['r'];C={c[0]:c for c in json.loads(json.loads(open('cst.txt').read()[5:]))}
R,ZB,PP=json.loads(json.loads(open('rds2.txt').read()[5:]))
e=next(e for e in S['ox'] if e[0]==4310);p=np.array(e[5][0]).reshape(-1,2);k=np.hypot(*(p-[868,-98]).T)>4;print('4310',(~k).sum(),p[~k].tolist());e[5]=[p[k].ravel().tolist()]
for r in R:
    if r[0]==0:
        q=np.array(r[2]).reshape(-1,2);m=np.hypot(*(q-[868,-98]).T)>4
        if 0<(~m).sum()<4 and len(q)>8:r[2]=q[m].ravel().tolist();print('rds2 ok')
if not any(e[0]==3978 for e in S['ox']):
    r=LineString(np.array(C[3969][4]).reshape(-1,2));l=LineString(np.array(C[3978][4]).reshape(-1,2));n=[]
    for t in np.unique(np.r_[np.arange(0,l.length,3),l.length]):
        q=np.array(l.interpolate(t).coords[0]);s=r.project(Point(q));f=np.array(r.interpolate(s).coords[0]);d=np.hypot(*(q-f));w=C[3969][2]/2+.97
        if .1<s<r.length-.1 and 2<d<w:q=f+(q-f)/d*w
        n.append(q)
    n=np.round(np.array(LineString(n).simplify(.06).coords),2);print('3978',n.tolist());S['ox'].append([3978,D[3978][3][0],D[3978][3][1],0,1.8,[n.ravel().tolist()]])
json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
P=Z+'zlin_povrch.png';im=Image.open(P);A=np.array(im);Q=np.load('pasky2.npy');n=0
zv={i for i,c in C.items() if c[5]};
for x,z,w,i,t,nx,nz,_,_,b,v in Q:
    u=int(t) in(12,21,32,22) and w<=.9 and v<.08
    if not(u or int(i)==2692):continue
    for o in(-w/2,0,w/2):
        r,c=int((z+nz*o+6800)//2),int((x+nx*o+3500)//2)
        if 4<=A[r,c]<=10:A[r,c]=11 if int(i)==2692 else 1;n+=1
o=Image.fromarray(A,'P');o.putpalette(im.getpalette());o.save(P,optimize=True);print('buněk',n)
Q=Q[(Q[:,3]==4247)];print(Q[:8,[2,4,9,10]].round(2).tolist())
