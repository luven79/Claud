"""stan84p.py – přidá ručně schválené řady ze stan84.json a řadu na Okružní do stan83n.json (základ stan83n_0.json) a obnoví seznam v cary83.js"""
import json,numpy as np,os,re,shutil
from shapely.geometry import Polygon,Point
if not os.path.exists('stan83n_0.json'):shutil.copy('stan83n.json','stan83n_0.json')
N=json.load(open('stan83n_0.json'));R=sorted(json.load(open('stan84.json')),key=lambda r:-r[0]);D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['pk'];M=np.load('hrM.npy',mmap_mode='r');n0=len(N)
S=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['l'],float).reshape(-1,3)[:,:2]/10;S=np.vstack([S,np.array([[(l[0]+l[2])/2,(l[1]+l[3])/2] for l in N])])
for q in (0,1,2,3,4,5,6,8,12,13,14,15,27,33,35,45,69,86):
    s,st,ph,off,m,fr,am,cx,cz,ux,uz,L,W,n=R[q];u=np.array([ux,uz]);v=np.array([-uz,ux]);h=min(W-.3,5)/2;P=Polygon(np.reshape(D[int(n)],(-1,2))).buffer(.4)
    for x in np.arange(-L/2+ph,L/2+.01,st):
        c=np.array([cx,cz])+u*x+v*off
        if not P.contains(Point(c)) or M[int((c[1]+6800)*2),int((c[0]+7250)*2)]>0 or np.hypot(*(S-c).T).min()<1.2:continue
        a,b=c-v*h,c+v*h;N.append([*map(float,a),*map(float,b),12])
X=[-432+p/14 for p in (25,60,95,130,165,200,235,270,305,340,375,410,445,478,513,548,583,621,660)]
for x in X:N.append([x,-1085.2,x,-1080.6,12])
for a,b in ((-2,-1),(-3,-2)):N+=[[X[a],-1085.1,X[b],-1080.7,12],[X[a],-1080.7,X[b],-1085.1,12]]
print(n0,'→',len(N));N=[[round(float(v),2) for v in l] for l in N];json.dump(N,open('stan83n.json','w'))
print([(q,round(R[q][7]),round(R[q][8])) for q in (0,1,2,3,4,5,6,8,12,13,14,15,27,33,35,45,69,86)]);s=open('cary83.js').read();i=s.index('[[');k=s.index(']]',i)+2;print(s[max(0,i-60):i],s[k:k+60]);json.loads(s[i:k]);old=json.loads(s[i:k]);print(len(old),old[0],len(old[0]))
s=s[:i]+json.dumps(N,separators=(',',':'))+s[k:];open('cary83.js','w').write(s)
