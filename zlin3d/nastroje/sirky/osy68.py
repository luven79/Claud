"""Ručně odečtené okraje asfaltu (m od osy; záporná strana vlevo na pásu mer.py) -> posun osy a šířka: klíč ox + rds2.txt.
Hodnota [a,b] pro celou ulici nebo [[t,a,b],…] po délce (t 0..1). python3 osy68.py [zapis]"""
import json,math,sys,numpy as np
from collections import defaultdict
Z='/home/user/Claud/zlin3d/zlin_sirky.json'
T={3683:[-2.9,4.4],739:[-2.3,4],2907:[-2.9,4],4250:[-4.2,4.5],1270:[-5.4,3.6],551:[-1.7,3.9],253:[-2.5,4.5],687:[-2,4.2],4570:[-3.8,4.3],977:[-3.9,5.5],3930:[-6,6.3],
3112:[-2.8,4.1],2400:[-2.9,3.4],4333:[[0,-3.6,4.6],[.55,-3.8,4.8],[.85,-6.3,5],[1,-6.3,5]],4396:[-2.9,4.8],3490:[[0,-7.3,3.4],[.5,-7.1,3.4],[.62,-5.5,3.4],[1,-5.5,3.4]],
5637:[-2.1,3.8],5668:[-2.2,4.1],333:[[0,-5.8,4.2],[.4,-4.8,4.5],[.6,-4.2,6],[1,-3.8,6]],4401:[-5.7,3.6],4994:[-4.1,2],3360:[-5.7,5.2],2092:[-2.6,4.7],5031:[-3.5,4.4],
413:[-1.9,3.8],1838:[-4.1,2],1854:[-.9,3.8],1102:[-2,4.4],2853:[-4.9,1.8],1630:[-1.4,4.4],2692:[-3.2,4.6],847:[-4.7,2],4102:[-2.3,4.9],
537:[-2.3,4],3125:[-2.7,3.8],4004:[-2.2,2.2],1724:[[0,-2,2],[.42,-2,2.2],[.62,-4.8,.8],[1,-4.8,.8]],4461:[-4.7,4.6],3916:[-2.8,4.2],1646:[-1.6,3.3],359:[-2,4],579:[-2.1,3.8],557:[-1.9,3.6],1640:[-1.4,3.6],
3050:[[0,-3.1,4.9],[.54,-3.1,4.9],[.68,-5.2,2.8],[1,-5.2,2.8]],434:[-.1,2.9],1672:[-2,3.7],1673:[-2.6,3.9],5848:[-1.7,3.8],1524:[-2,3.5],953:[-1.8,3.6],4265:[-4.8,.2],1621:[-3.3,1.1],3670:[-.1,4.3],5382:[-4.8,2.2],
5551:[-1.2,5.2],3336:[-3.8,1.3],3052:[-4.7,2],4544:[-4.2,2],819:[-2.3,3.8],24:[-3.3,.9],5061:[-3,5.2],594:[-5.1,4],3621:[[0,-4.8,6.9],[.6,-3.4,6.9],[1,-3.3,6.9]],907:[-1.8,3.8],3584:[-4.3,6.7],
1656:[-2,4],264:[-3.1,3.6],5179:[-2.4,3.8],871:[-5.2,4.6],419:[-2.4,3.3],4247:[-2.9,4.9],4474:[[0,-3,3],[.5,-3,3],[.62,-5,1.2],[.72,-5.2,1.3],[.81,-4.6,2.3],[1,-4,2.6]],
3677:[[0,-1.5,5.5],[.45,-2,5],[.6,-2.8,4.1],[.75,-2.2,4.8],[1,-2.2,4.8]],3937:[-4.2,2.6],2061:[[0,-3,3.7],[.45,-3.2,3.2],[.65,-4.5,2.2],[.85,-4,2.8],[1,-3.5,3.3]],3695:[-2.4,4.4],1635:[-2.7,2],
2827:[-2.8,.8],5534:[[0,-3.2,3.6],[.35,-1.9,4.7],[.65,-1.9,4.7],[.95,-3.9,2.8],[1,-3.9,2.8]],4109:[-2.2,4.2],1523:[-1.1,3],3513:[-6.6,9],1590:[-1,3.4],860:[-2.1,3.7],4083:[-3.5,.8],4437:[-6.4,2.7],4308:[-5,3.8],
4983:[-3,4],3574:[-2.9,1.4],3581:[-2.8,1.8],3261:[-3.2,.5],3969:[-5,2.5],523:[-1.7,4.1],3370:[-4.7,5.3],410:[-2.2,3.8],3550:[-2.6,6],4378:[-2.7,4.9],370:[-3.2,3.9],1893:[-6,6.6],
1126:[-3.7,2.5],3580:[[0,-1,4.4],[.5,-.2,4.8],[1,-.2,4.8]],4531:[-3.6,3.1],356:[-2,4.2],1608:[-2.1,3.9],881:[-1.8,3.9],5407:[-4.5,2.3],890:[-1.7,3.9]}
# plochy asfaltu v místech s proměnnou šířkou (odbočovací pruhy, zálivy); odměřeno od původní osy
AV={4004:[[.05,-4.4,1.8],[.6,-4.4,1.8]],1270:[[.18,-5.5,3],[.3,-6.6,3],[.4,-7.2,3],[.62,-7.2,3],[.72,-5.5,3]],3677:[[.1,-7,6.4],[.3,-6.8,6.4],[.36,-5,5.9],[.52,-2.8,4.6]],2061:[[.12,-6.9,3],[.4,-7,3],[.5,-6,2.6]],
2843:[[.15,-3.2,2.8],[.24,-7.2,2.8],[.86,-7.2,2.8],[.95,-5,2.8]],4985:[[.2,-6.5,5],[.4,-7,6],[.8,-7,6.4]],3570:[[.1,-7,5],[.7,-7,5]],3580:[[0,-4.3,6.5],[.35,-4.3,6],[.5,-.5,5.2]],3610:[[0,-4.4,6.6],[1,-4,6]]}
C=[c for c in json.loads(json.loads(open('cst.txt').read()[5:]))];B={c[0]:c for c in C};W=('primary','secondary','tertiary','residential','unclassified','motorway','service')
def body(l):return np.array(l,'f8').reshape(-1,2)
_K={}
def opr(k,t,o):
    """Oprava odečtu: starý výřez měl na jihu každé dlaždice 250 m snímek až o 1,75 m jižněji (měřítko 2014/2000). Průmět do kolmice, průměr okna, ze kterého se odečítalo."""
    if k not in _K:
        q=body(B[k][4]);D=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,D>.05]];D=np.hypot(*np.diff(q,axis=0).T);c=np.r_[0,np.cumsum(D)];L=c[-1];x=np.arange(0,L+.5,1.);f=lambda a:np.c_[np.interp(a,c,q[:,0]),np.interp(a,c,q[:,1])];P=f(x);u=f(np.minimum(x+2.5,L))-f(np.maximum(x-2.5,0));u/=np.hypot(*u.T)[:,None];_K[k]=(x/L,P,u[:,0],L)
    x,P,nz,L=_K[k];jed=k not in AV and not isinstance(T[k][0],list);m=np.abs(x-.5)*L<50 if jed else np.abs(x-t)*L<20
    return float(np.mean(nz[m]*.007/1.007*((P[m,1]+nz[m]*o)%250)))
# doladění po kontrole na opraveném snímku (m, levý a pravý okraj; seznam = podle délky)
E={4250:[0,.8],253:[-.6,-.6],687:[.4,.4],977:[1,1.2],4333:[[.2,.6,1.4],[.5,-1,.5],[1,-.6,.3]],4396:[.4,.4],5637:[[.4,0,0],[.7,.4,.5]],4994:[.4,.7],413:[[.5,0,0],[.75,-1.1,-1.1],[1,-1.1,-1.1]],1838:[.5,.5],4102:[.6,.5],4461:[-.5,-.4],
3050:[[0,0,0],[.5,-.6,-.9],[1,-.5,-.5]],434:[[.3,.3,0],[.55,-.7,-.7],[1,-.7,-.7]],1672:[0,.5],264:[[.7,0,0],[.85,-1.1,-1.1],[1,-1.1,-1.1]],4437:[-.8,.6],3574:[.4,.4],3581:[0,.4],4378:[.4,.4],1126:[.4,.4]}
def pr(k,t):
    a,b=pr0(k,t);e=E.get(k,[0,0])
    if isinstance(e[0],list):x=[q[0] for q in e];e=[np.interp(t,x,[q[1] for q in e]),np.interp(t,x,[q[2] for q in e])]
    return [a+e[0],b+e[1]]
def pr0(k,t):
    v=T[k]
    if not isinstance(v[0],list):c=opr(k,t,(v[0]+v[1])/2);return [v[0]-c,v[1]-c]
    x=[q[0] for q in v];a,b=np.interp(t,x,[q[1] for q in v]),np.interp(t,x,[q[2] for q in v]);c=opr(k,t,(a+b)/2);return [a-c,b-c]
KN=defaultdict(list)
for c in C:
    if c[1] in W:
        q=body(c[4])
        for e,d in((0,q[1]-q[0]),(-1,q[-2]-q[-1])):KN[tuple(np.round(q[e],0))].append((c[0],e,d/(np.hypot(*d) or 1)))
def posun(k,e):
    q=body(B[k][4]);d=q[1]-q[0] if e==0 else q[-1]-q[-2];u=d/np.hypot(*d);a,b=pr(k,0 if e==0 else 1);return np.array([-u[1],u[0]])*(a+b)/2
def konec(k,e):
    """posun konce: navazující posunutá ulice = průměr, navazující neposunutá = 0 (náběh), jinak posun celý"""
    q=body(B[k][4]);d=q[1]-q[0] if e==0 else q[-2]-q[-1];u=d/np.hypot(*d);N=[r for r in KN[tuple(np.round(q[e],0))] if r[0]!=k and u@r[2]<-.8 and B[r[0]][1]!='service']
    if not N:return None
    P=[posun(r[0],r[1]) for r in N if r[0] in T]
    return (posun(k,e)+sum(P))/(1+len(P)) if P else np.zeros(2)
def nova(k):
    q=body(B[k][4]);D=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,D>.05]];D=np.hypot(*np.diff(q,axis=0).T);s=np.r_[0,np.cumsum(D)];L=s[-1]
    t=np.unique(np.r_[s,np.arange(0,L,5),[min(L,6),max(0,L-6),min(L,12),max(0,L-12)]]);t=t[np.r_[True,np.diff(t)>.4]];t[-1]=L
    P=np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])];h=2.5;f=lambda a:np.c_[np.interp(a,s,q[:,0]),np.interp(a,s,q[:,1])];u=f(np.minimum(t+h,L))-f(np.maximum(t-h,0));u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]]
    ab=np.array([pr(k,a/L) for a in t]);o=n*(ab.mean(1))[:,None]
    for e in(0,-1):
        c=konec(k,e)
        if c is not None:r=np.clip((t if e==0 else L-t)/min(14,L*.45),0,1);r=r*r*(3-2*r);o=o*r[:,None]+c*(1-r)[:,None]
    R=P+o;w=float(np.round(np.median(ab[:,1]-ab[:,0]),1))
    def rdp(p,e=.06):
        if len(p)<3:return p
        a,b=p[0],p[-1];d=b-a;l=np.hypot(*d) or 1;h=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/l;i=int(h.argmax())
        return np.r_[rdp(p[:i+1])[:-1],rdp(p[i:])] if h[i]>e else p[[0,-1]]
    return np.round(rdp(R),2).ravel().tolist(),w
if __name__=='__main__':
    for k in T:
        if k not in B:print('chybí',k)
    N={k:nova(k) for k in T};json.dump({str(k):v for k,v in N.items()},open('osy68.json','w'));print(len(N),'ulic',round(sum(np.hypot(*np.diff(body(v[0]),axis=0).T).sum() for v in N.values())),'m')
    if 'zapis' in sys.argv:
        S=json.load(open('zaloha68b/zlin_sirky.json'));H={e[0] for e in S['ox']};D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['r']
        for k,(l,w) in N.items():
            assert k not in H;p=D[k][3];S['ox'].append([k,p[0],p[1],0,w,[l]])
        for k,v in AV.items():
            q=body(B[k][4]);d=np.hypot(*np.diff(q,axis=0).T);c=np.r_[0,np.cumsum(d)];L=c[-1];t=np.linspace(v[0][0],v[-1][0],max(3,int((v[-1][0]-v[0][0])*L/4)));f=lambda a:np.c_[np.interp(a,c,q[:,0]),np.interp(a,c,q[:,1])]
            u=f(np.minimum(t*L+2.5,L))-f(np.maximum(t*L-2.5,0));u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]];x=[w[0] for w in v];a=np.interp(t,x,[w[1] for w in v]);b=np.interp(t,x,[w[2] for w in v]);e=np.array([opr(k,g,(h+i)/2) for g,h,i in zip(t,a,b)]);a=(a-e)[:,None];b=(b-e)[:,None]
            S['av'].append([B[k][1],np.round(np.r_[f(t*L)+n*a,(f(t*L)+n*b)[::-1]],2).ravel().tolist()])
        for e in S['ox']:
            if e[0]==3585:e[5][0][-4:]=[-365.6,-18.05,-366.05,-18.45]
        json.dump(S,open(Z,'w'),separators=(',',':'),ensure_ascii=False)
        R,ZB,PP=json.loads(json.loads(open('zaloha68b/rds2.txt').read()[5:]));nf=[]
        for k,(l,w) in N.items():
            o=B[k][4];f=[i for i,r in enumerate(R) if math.hypot(r[2][0]-o[0],r[2][1]-o[1])<.6 and math.hypot(r[2][-2]-o[-2],r[2][-1]-o[-1])<.6 and len(r[2])==len(o)]
            if not f:f=[i for i,r in enumerate(R) if math.hypot(r[2][0]-o[0],r[2][1]-o[1])<.6 and math.hypot(r[2][-2]-o[-2],r[2][-1]-o[-1])<.6]
            if len(f)!=1:nf.append((k,len(f)));
            if f:R[f[0]]=[R[f[0]][0],w,l]
        print('nenalezeno/víc',nf);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
