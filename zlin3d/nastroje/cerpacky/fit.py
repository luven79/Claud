import numpy as np
from scipy.optimize import least_squares as LS
SE=(1345.7,-5797.7);NE=(1341,-5813);NW=(1315.3,-5804.7);GN=(1347.9,-5798.7);GS=(1351.7,-5786.2);RI=(1348.9,-5789.6)
F={0:((1374,-5801),[(SE,265),(NE,776),(GN,388),(RI,55)]),1:((1382,-5777),[(SE,490),(NE,817),(RI,315),(GS,175)]),2:((1366,-5825),[(GS,201),(GN,326),(NE,626),(NW,828),(SE,336),(RI,234)])}
P={}
for k,(p0,O) in F.items():
    def f(v):
        r=[]
        for (x,z),px in O:
            a=np.degrees(np.arctan2(x-v[0],-(z-v[1])));r.append(((a-v[2]-(px-750)*.07)+180)%360-180)
        return r+[(v[0]-p0[0])*.05,(v[1]-p0[1])*.05]
    b=min((LS(f,[*p0,h]) for h in (180,220,260,300)),key=lambda s:s.cost);P[k]=b.x;print(k,np.round(b.x,1),'zbytky',np.round(b.fun,1))
def tri(L):
    A=[];B=[]
    for k,px in L:
        a=np.radians(P[k][2]+(px-750)*.07);n=np.array([np.cos(a),np.sin(a)]);A.append(n);B.append(n@P[k][:2])
    return np.round(np.linalg.lstsq(np.array(A),np.array(B),rcond=None)[0],1)
print('totem',tri([(1,1245),(2,1030)]))
np.save('cerp/P.npy',np.array([P[k] for k in(0,1,2)]))
print('--- společný posun')
T={};
for k,(p0,O) in F.items():T[k]=np.degrees(np.arctan2(1337-p0[0],-(-5795-p0[1])))%360
def g(v,full=False):
    r=[]
    for k,(p0,O) in F.items():
        for (x,z),px in O:
            a=np.degrees(np.arctan2(x-p0[0]-v[0],-(z-p0[1]-v[1])));r.append(((a-T[k]-v[2]-v[3+k]-(px-750)*.07)+180)%360-180)
    return r+[v[0]*.05,v[1]*.05]+[q*.6 for q in v[3:]]
b=LS(g,[0,0,20,0,0,0],loss='soft_l1');print(np.round(b.x,1),np.round(g(b.x),1))
v=b.x
for k,(p0,O) in F.items():P[k]=np.array([p0[0]+v[0],p0[1]+v[1],T[k]+v[2]+v[3+k]])
print({k:np.round(p,1) for k,p in P.items()})
print('totem',tri([(1,1245),(2,1030)]))
print('ostr1 S sloup',tri([(0,671),(2,615)]),tri([(0,671),(2,615),(1,710)]))
print('ostr1 J sloup',tri([(0,556),(2,538)]),tri([(0,556),(1,563)]))
for a in (634,652):
    for c in (688,698,759):print(a,c,tri([(0,a),(2,c)]))
print('--- okna')
a=np.array([1347.6,-5798.3]);b2=np.array([1351.4,-5786.6]);L=np.hypot(*(b2-a));u=(b2-a)/L
def na(k,px,a=a,u=u):
    t=np.radians(P[k][2]+(px-750)*.07);n=np.array([np.cos(t),np.sin(t)]);return round(float((n@P[k][:2]-n@a)/(n@u)),1)
print('štít od S rohu: štěrbiny',[na(2,p) for p in (252,237,227)],'okno',[na(2,p) for p in (225,214)],[na(1,p) for p in (260,202)],'roh',na(2,278),'L',round(L,1))
a3=np.array([1347.6,-5798.3]);u3=np.array([1329.6,-5792.6])-a3;L3=np.hypot(*u3);u3/=L3
print('výloha od V rohu',[na(2,180+q/2.5,a3,u3) for q in (245,560,600,700,720,745,780,805,840,862,885)],'L',round(L3,1))
