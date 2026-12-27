# nové čáry (znaceni68.json) přidat jen u rozšířených vozovek a jen tam, kde žádné značení není; vždy ze zálohy zaloha68/zlin_znaceni.json
import json,numpy as np,cv2
from scipy.spatial import cKDTree
D=json.load(open('zaloha68/zlin_znaceni.json'));N=json.load(open('znaceni68.json'));N_=json.load(open('osy68.json'));AV=[np.array(q[1],float).reshape(-1,2) for q in json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av']]
C=json.loads(json.loads(open('cst68.txt').read()[5:]))
hus=lambda p,s=.4:np.vstack([a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))/s)+1))[:,None] for a,b in zip(p,p[1:])]) if len(p)>1 else np.empty((0,2))
E=[hus(np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20) for l in D['l']]
R=np.array(D['r'],float).reshape(-1,5)
def usek(x,z,L,a):u=np.array([np.cos(a),np.sin(a)])*L/2;return hus(np.array([[x,z]-u,[x,z]+u]))
E+=[usek(x/20,z/20,L/20,a/1000) for x,z,L,w,a in R]+[hus(np.cumsum(np.array(p,float).reshape(-1,2),0)/20) for p in D['p']];T=cKDTree(np.vstack(E))
zz=np.array(D['z'],float).reshape(-1,5);ZT=cKDTree(zz[:,:2]/20)
# asfalt = pás silnice nebo av
P=[];W=[]
for c in C:
    if c[1] in('footway','path','steps','rail','tram','track','cycleway','pedestrian'):continue
    q=hus(np.array(c[4],float).reshape(-1,2),1.);P.append(q);W+=[(c[2] or 5)/2]*len(q)
P=np.vstack(P);W=np.array(W);RT=cKDTree(P);VT=cKDTree(np.vstack([hus(np.vstack([q,q[:1]]),1.) for q in AV]))
G={}
for q in AV:
    a,b=q.min(0)//50;c,d=q.max(0)//50
    for i in range(int(a),int(c)+1):
        for j in range(int(b),int(d)+1):G.setdefault((i,j),[]).append(np.round(q*100).astype('i4'))
def asf(p):
    d,k=RT.query(p,k=8);o=(d<W[k]-.05).any(1)
    for n in np.flatnonzero(~o):
        x,z=p[n]
        o[n]=any(cv2.pointPolygonTest(q,(float(x*100),float(z*100)),False)>=0 for q in G.get((int(x//50),int(z//50)),[]))
    return o
NT=cKDTree(np.vstack([hus(np.array(l).reshape(-1,2),1.) for l,_ in N_.values()]));NW=np.concatenate([[w/2+.3]*len(hus(np.array(l).reshape(-1,2),1.)) for l,w in N_.values()])
M_=json.load(open('osy68m.json'));MT=cKDTree(np.array(M_).reshape(-1,2))
def bl(p):
    d,k=NT.query(p,k=6);return (d<NW[k]).any(1)|(MT.query(p)[0]<2)
nl=nr=np_=nz=0;dl=0.;ND={k:list(v) for k,v in D.items()}
for l in N['l']:
    p=np.array(l[1:],float).reshape(-1,2)
    if not bl(p).any():continue
    h=hus(p);k=bl(h)&asf(h)&(T.query(h)[0]>.65)
    e=np.flatnonzero(np.diff(np.r_[False,k,False].astype(int)))
    for a,b in zip(e[::2],e[1::2]):
        c=h[a:b]
        if len(c)<2 or np.hypot(*(c[-1]-c[0]))<.45:continue
        f=c.astype('f4').reshape(-1,1,2);tur=lambda q:np.abs((np.diff(np.arctan2(*np.diff(q,axis=0).T[::-1]))+np.pi)%(2*np.pi)-np.pi).sum() if len(q)>2 else 0
        for ep in(.1,.35,.7,1.1):
            c=cv2.approxPolyDP(f,ep,False)[:,0]
            if tur(c)<.35:break
        else:continue
        g=np.round(c*20).astype(int);ND['l'].append([int(round(l[0]*100)),*g[0].tolist(),*np.diff(g,axis=0).ravel().tolist()]);nl+=1;dl+=np.hypot(*np.diff(c,axis=0).T).sum()
for x,z,L,w,a in N['r']:
    h=usek(x,z,L,a)
    if bl(h).any() and asf(h).mean()>.8 and (T.query(h)[0]>.55).mean()>.8:ND['r']+=[round(x*20),round(z*20),round(L*20),round(w*100),round((a%np.pi)*1000)];nr+=1
for q in N['p']:
    p=np.array(q,float).reshape(-1,2)
    if bl(p).any() and asf(p).all() and (T.query(p)[0]>.5).mean()>.7:g=np.round(p*20).astype(int);ND['p'].append([*g[0].tolist(),*np.diff(g,axis=0).ravel().tolist()]);np_+=1
for x,z,a,E2,L in N['z']:
    p=np.array([[x,z]])
    if bl(p).any() and ZT.query(p)[0][0]>5:ND['z']+=[round(x*20),round(z*20),round((a%np.pi)*1000),round(E2*20),round(L*20)];nz+=1
# roztřesené čáry (hlavně podél šraf) narovnat
def zb(q):
    if len(q)<4:return 0
    w=np.arctan2(*np.diff(q,axis=0).T[::-1]);d=(np.diff(w)+np.pi)%(2*np.pi)-np.pi;return np.abs(d).sum()-abs(d.sum())
nv=0
for i,l in enumerate(ND['l']):
    q=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20
    if zb(q)<.7:continue
    for ep in(.2,.35,.5,.7,.9):
        c=cv2.approxPolyDP(q.astype('f4').reshape(-1,1,2),ep,False)[:,0]
        if zb(c)<.4:g=np.round(c*20).astype(int);ND['l'][i]=[l[0],*g[0].tolist(),*np.diff(g,axis=0).ravel().tolist()];nv+=1;break
print('narovnáno',nv)
json.dump(ND,open('/home/user/Claud/zlin3d/zlin_znaceni.json','w'),separators=(',',':'),ensure_ascii=False);print('čar',nl,'m',round(dl),'krátkých',nr,'šipek',np_,'přechodů',nz)
