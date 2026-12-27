"""Ručně odečtené šipky, stopčáry a čáry v rozšířených ulicích (id ulice, poloha podél nové osy, odstup; zlup.py). Volá se po zpridat68.py."""
import json,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
import zpas
P='/home/user/Claud/zlin3d/zlin_znaceni.json';D=json.load(open(P))
A=[(3360,57.2,3.3,1,'S'),(3360,67.3,3.45,1,'S'),(3360,77.4,3.6,1,'S'),(3360,67.2,6.4,1,'R'),(3360,77,6.6,1,'R'),(3360,87,6.6,1,'R'),
(3930,43.7,-.1,1,'L'),(3930,58.7,-.1,1,'L'),(3930,73.5,-.2,1,'L'),(3930,43.4,3.4,1,'SR'),(3930,58.6,3.3,1,'SR'),(3370,12.8,.4,-1,'L'),(3370,26.5,.5,-1,'L'),
(3490,31.8,-2.6,-1,'SR'),(3490,46.5,-3.1,-1,'SR'),(3490,61.2,-3.6,-1,'SR'),(3490,31.8,1.2,-1,'S'),(3490,61.4,.1,-1,'S'),
(4985,26.2,-4.95,-1,'SR'),(4985,26.2,-1.9,-1,'L'),(4985,54.2,-1.15,1,'L'),(4985,64.2,-1.35,1,'L'),(4985,64.2,5.75,1,'R'),(4985,54.3,5.85,1,'R'),
(1270,32,1.15,-1,'L'),(1270,72,.5,-1,'L'),(1270,138.2,-1.35,1,'L'),(1270,138.2,2.05,1,'S'),(3621,10,-4.45,-1,'R'),(3621,10,-1.3,-1,'S'),(3621,30.2,-2.2,-1,'SR'),(333,18.9,-3.95,-1,'R'),(333,33.9,-.6,-1,'L')]
SL=[(3370,5.1,0,2,1),(3490,24.2,-3.8,3.1,1),(4985,18.4,-6.3,-.4,1),(1270,24.4,-4,2.9,1),(1270,170.8,-2.8,.5,1),(3621,4,-5.4,.5,1),(333,11.2,-4.9,1.7,1),(3930,81.5,-1.9,5,0),(4985,71.9,-3,6.9,0)]
CA=[(3360,78,5.35,94,5.2),(3930,72,1.35,81.3,1.1),(3370,2,2.1,22,2.2),(3490,24.5,-.3,52,-1.35),(4985,18.8,-3.45,30.5,-3.4),(4985,52.6,.5,55.7,.45),(4985,61.5,3.9,71.6,3.9),(4985,53,3.9,56,3.9),(4985,57.3,3.9,60.3,3.9)]
def vzor(k):
    o=[]
    if 'S' in k:o+=[box(-2.4,-.08,1.05,.08),Polygon([(.95,-.28),(2.4,0),(.95,.28)])]
    else:o+=[box(-2.4,-.08,.35,.08)]
    for c,d in(('R',1),('L',-1)):
        if c in k and 'S' in k:o+=[Polygon([(-.8,0),(-.5,0),(.35,.42*d),(.2,.52*d)]),Polygon([(.45,.2*d),(1.1,.75*d),(-.05,.72*d)])]
        elif c in k:o+=[Polygon([(.1,-.08),(.45,-.08),(1.25,.3*d),(1.1,.48*d),(.3,.08*d)]).buffer(0),Polygon([(1.2,.06*d),(2.4,.62*d),(.85,.68*d)])]
    g=unary_union(o);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area);return np.array(g.simplify(.015).exterior.coords)[:-1]
def loc(k,pts):
    q,c=zpas.osa(k);t=np.arange(0,c[-1],.5);B,u=zpas.bod(k,t,0);i=((pts[:,None]-B[None])**2).sum(2).argmin(1);d=pts-B[i];return t[i]+(d*u[i]).sum(1),d[:,0]*-u[i][:,1]+d[:,1]*u[i][:,0]
def smaz(k,t0,t1,o0,o1):
    n=0;c=zpas.bod(k,(t0+t1)/2,0)[0][0]
    for key in('l','p'):
        N=[]
        for l in D[key]:
            q=np.array(l[1:] if key=='l' else l,float).reshape(-1,2).cumsum(0)/20
            if abs(q[0]-c).max()<40:
                t,o=loc(k,q)
                if ((t>t0)&(t<t1)&(o>o0)&(o<o1)).all():n+=1;continue
            N.append(l)
        D[key]=N
    r=np.array(D['r'],float).reshape(-1,5);m=np.ones(len(r),bool);j=np.flatnonzero((abs(r[:,:2]/20-c)<40).all(1))
    if len(j):t,o=loc(k,r[j,:2]/20);m[j]=~((t>t0)&(t<t1)&(o>o0)&(o<o1)&(r[j,2]/20<5.2));n+=(~m).sum();D['r']=[int(v) for v in r[m].ravel()]
    return n
n=smaz(3930,55,79,3.8,6.4)+smaz(333,3,8,-2,8)+smaz(4985,9,13,-3,5)
for k,t,o,s,z in A:
    n+=smaz(k,t-3,t+3,o-.75,o+.75);p,u=zpas.bod(k,t,o);u=u[0]*s;w=np.array([-u[1],u[0]]);v=vzor(z);g=np.round((p[0]+v[:,:1]*u+v[:,1:]*w)*20).astype(int);D['p'].append([*g[0].tolist(),*np.diff(g,axis=0).ravel().tolist()])
def cara(w,a,b):g=np.round(np.array([a,b])*20).astype(int);D['l'].append([w,*g[0].tolist(),*(g[1]-g[0]).tolist()])
for k,t,a,b,pl in SL:
    f=lambda o:zpas.bod(k,t,o)[0][0]
    if pl:cara(50,f(a),f(b))
    else:
        m=round((b-a)/1.3)
        for i in range(m):c=a+(i+.5)*(b-a)/m;cara(45,f(c-.42),f(c+.42))
for k,a,oa,b,ob in CA:cara(12,zpas.bod(k,a,oa)[0][0],zpas.bod(k,b,ob)[0][0])
json.dump(D,open(P,'w'),separators=(',',':'),ensure_ascii=False);print('šipek',len(A),'nahrazeno',n)
