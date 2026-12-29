"""stan83b.py [zak.json] – z řad stan83.json jednotlivé čáry: bez duplicit a bez už nakreslených, podélné čáry, listy ke kontrole stl_N.jpg"""
import json,sys,os
src=open('stan83.py').read().split("def dlz")[0].split('"""',2)[2];exec(src);exec("def dlz"+open('stan83.py').read().split("def dlz")[1].split("O=json.load")[0])
V=json.load(open('stan83.json'));ZAK=set(json.load(open('stan83zak.json'))) if os.path.exists('stan83zak.json') else set()
Z_='/home/user/Claud/zlin3d/';J=json.load(open('zeb/zn83_pred.json' if os.path.exists('zeb/zn83_pred.json') else Z_+'zlin_znaceni.json'));S=[]
_A=np.array(json.load(open(Z_+'zlin_auta.json'))['l'],float).reshape(-1,3)
for x,z,a in _A:
    a=np.radians(a);S+=[(x/10+np.cos(a)*e,z/10+np.sin(a)*e,a) for e in(-2,-1,0,1,2)]
for q in J['l']:
    x,z=q[1]/20,q[2]/20
    for a in range(3,len(q)-1,2):
        dx,dz=q[a]/20,q[a+1]/20;n=max(1,int(np.hypot(dx,dz)/.8));S+=[(x+dx*k/n,z+dz*k/n,np.arctan2(dz,dx)) for k in range(n+1)];x+=dx;z+=dz
for k in range(0,len(J['r']),5):
    X,Y,l,w,a=J['r'][k:k+5];S+=[(X/20+np.cos(a/1000)*l/40*e,Y/20+np.sin(a/1000)*l/40*e,a/1000) for e in(-.9,-.5,0,.5,.9)]
G={}
def add(x,z,a,k):G.setdefault((int(x//2),int(z//2)),[]).append((x,z,a,k))
for x,z,a in S:add(x,z,a,-1)
def bliz(x,z,u,v,tol=.7):
    for a in(-1,0,1):
        for b in(-1,0,1):
            for q in G.get((int(x//2)+a,int(z//2)+b),()):
                if abs(np.cos(q[2])*v-np.sin(q[2])*u)<.25 and abs(-(x-q[0])*v+(z-q[1])*u)<tol and np.hypot(x-q[0],z-q[1])<1.2:return True
    return False
import math
RW=json.loads(json.loads(open('wk2.txt').read().strip()[5:]))['r'];QQ={}
for c,wd,l in RW:
    if c in('path','footway','steps','track','cycleway','pedestrian'):continue
    for a in range(0,len(l)-3,2):
        n=max(1,int(math.hypot(l[a+2]-l[a],l[a+3]-l[a+1])/4));d=math.atan2(l[a+3]-l[a+1],l[a+2]-l[a])
        for i in range(n+1):
            x=l[a]+(l[a+2]-l[a])*i/n;z=l[a+1]+(l[a+3]-l[a+1])*i/n;QQ.setdefault((int(x//10),int(z//10)),[]).append((x,z,d,wd or 6))
PAR=np.load('parr.npy',mmap_mode='r')
def rovn(x,z,u,v):
    for a in(-1,0,1):
        for b_ in(-1,0,1):
            for q in QQ.get((int(x//10)+a,int(z//10)+b_),()):
                if math.hypot(x-q[0],z-q[1])<q[3]/2+3 and abs(math.cos(q[2])*u+math.sin(q[2])*v)>.93:return True
    return False
V.sort(key=lambda q:-len(q['T']));OUT=[]
for q in V:
    u,v=q['u'],q['v'];e0,e1=q['e'];dl_=e1-e0
    if dl_<3.2 or dl_>11.6:continue
    f=lambda t_,s_:(lambda ww:((ww+s_)*u-t_*v,(ww+s_)*v+t_*u))((t_-q['t0'])*q['c'][0]+q['c'][1])
    mm=[f(t_,(e0+e1)/2) for t_ in q['T']]
    if np.mean([rovn(*p,u,v) for p in mm])>.34 or np.mean([PAR[int(p[1]+6800),int(p[0]+7250)]==7 for p in mm])>.5:continue
    L=[]
    for t_,h in [(t_,0) for t_ in q['T']]+[(t_,1) for t_ in q['H']]:
        pts=[f(t_,s_) for s_ in np.arange(e0+.3,e1-.2,.8)];bl=np.mean([bliz(*p,u,v) for p in pts]);dl2=np.mean([dlz(*p) for p in pts])
        if bl>.35 or dl2<.45:continue
        L.append([*f(t_,e0),*f(t_,e1),h])
    L.sort(key=lambda l:-l[0]*v+l[1]*u);seg=[[]]
    for l in L:
        if seg[-1] and abs((l[0]-seg[-1][-1][0])*-v+(l[1]-seg[-1][-1][1])*u)>q['st']*3.3:seg.append([])
        seg[-1].append(l)
    L=[l for g_ in seg if sum(1 for l in g_ if not l[4])>=3 for l in g_]
    while L and L[0][4]:L=L[1:]
    while L and L[-1][4]:L=L[:-1]
    if sum(1 for l in L if not l[4])<3:continue
    for l in L:
        n=max(2,int(dl_/.8))
        for i in range(n+1):add(l[0]+(l[2]-l[0])*i/n,l[1]+(l[3]-l[1])*i/n,np.arctan2(v,u),q['k'])
    # podélné čáry (okraje a středy řady)
    Tt=sorted(q['T']+q['H']);PD=[];ss=np.arange(-1.25,1.26,.25)
    cand=np.arange(e0-.25,e1+.26,.25);best=[]
    r0=np.array(f(Tt[0],0));r1=np.array(f(Tt[-1],0));D_=r1-r0;Ln=np.hypot(*D_);D_=D_/Ln if Ln>0 else D_
    tc=np.arange(Tt[0]+q['st']/2,Tt[-1],q['st']);tc=[t_ for t_ in tc if any(abs(t_-x)<q['st']*.75 for x in Tt)]
    sc=[]
    for s_ in cand:
        if not tc:break
        R=pro(np.array([f(t_,s_) for t_ in tc]),D_[0],D_[1],ss*.8,.13);sc.append((np.mean([ (r[2][0]>.7 and r[2][1]>.03) for r in R]),float(np.median([r[2][1] for r in R])),[bool(r[2][0]>.7 and r[2][1]>.03) for r in R]))
    if sc:
        a=np.array([x[0] for x in sc]);b=np.array([x[1] for x in sc]);
        for i in np.argsort(-a*10-b):
            if a[i]<.5:break
            if any(abs(cand[i]-cand[j])<1.5 for j in best):continue
            best.append(i)
            run=None
            for t_,okk in list(zip(tc,sc[i][2]))+[(None,False)]:
                if okk:
                    if run is None:run=[t_-q['st']/2,t_+q['st']/2]
                    elif t_-q['st']/2-run[1]<q['st']*1.6:run[1]=t_+q['st']/2
                    else:PD.append((run,cand[i]));run=[t_-q['st']/2,t_+q['st']/2]
            if run and run[1]-run[0]>4:PD.append((run,cand[i]))
    P_=[]
    for (a_,b_),s_ in PD:
        p,r=f(a_,s_),f(b_,s_);n=max(2,int((b_-a_)/.8));pp=[(p[0]+(r[0]-p[0])*i/n,p[1]+(r[1]-p[1])*i/n) for i in range(n+1)]
        if np.mean([bliz(*x,D_[0],D_[1]) for x in pp])>.35:continue
        for x in pp:add(*x,np.arctan2(D_[1],D_[0]),q['k'])
        P_.append([*p,*r])
    OUT.append(dict(k=q['k'],L=L,P=P_,w=q['w'],dl=dl_,kn=q['kn'],st=q['st']))
VYR=json.load(open('stan83v.json'));OUT=[o for o in OUT if not any(abs(np.mean([l[0]+l[2] for l in o['L']])/2-x)<r and abs(np.mean([l[1]+l[3] for l in o['L']])/2-z)<r for x,z,r in VYR)]
print('řad',len(OUT),'čar',sum(len(o['L']) for o in OUT),'podélných',sum(len(o['P']) for o in OUT));json.dump(OUT,open('stan83o.json','w'))
def vyr(cx,cz,h):
    n=int(h*8);xs=cx-h+np.arange(n)/4;zs=cz-h+np.arange(n)/4;im=np.zeros((n,n,3),'u1')
    for i in np.unique((xs//250).astype(int)):
        for j in np.unique((zs//250).astype(int)):
            k=ID.get((int(i),int(j)))
            if k is None:continue
            a=np.flatnonzero(xs//250==i);b=np.flatnonzero(zs//250==j);im[np.ix_(b,a)]=np.array(D[k])[np.ix_(((zs[b]-j*250)*4).astype(int),((xs[a]-i*250)*4).astype(int))]
    return im
T=300;OUT=[o for o in OUT if o['k'] not in ZAK]
for s0 in range(0,len(OUT),30):
    W=np.zeros((5*T,6*T,3),'u1')
    for q,o in enumerate(OUT[s0:s0+30]):
        p=np.array([l[:2] for l in o['L']]+[l[2:4] for l in o['L']]);h=max(12,np.ptp(p[:,0])/2+4,np.ptp(p[:,1])/2+4);cx,cz=(p[:,0].min()+p[:,0].max())/2,(p[:,1].min()+p[:,1].max())/2
        I=vyr(cx,cz,h).astype('f4');I=np.clip(255*(I/255)**.7*.85,0,255).astype('u1')[...,::-1];I=cv2.resize(I,(T,T),interpolation=cv2.INTER_CUBIC);f=lambda a,b:(int((a-cx+h)/(2*h)*T),int((b-cz+h)/(2*h)*T))
        for l in o['L']:cv2.line(I,f(*l[:2]),f(*l[2:4]),(0,140,255) if l[4] else (0,255,255),1,8)
        for l in o['P']:cv2.line(I,f(*l[:2]),f(*l[2:4]),(255,80,255),1,8)
        cv2.putText(I,f"{o['k']}: {cx:.0f},{cz:.0f} n{len(o['L'])} w{o['w']:.2f} l{o['dl']:.1f}",(3,12),0,.4,(0,255,0),1);cv2.rectangle(I,(0,0),(T-1,T-1),(0,0,0),1);W[q//6*T:q//6*T+T,q%6*T:q%6*T+T]=I
    cv2.imwrite(f'stl_{s0//30}.jpg',W,[1,88])
