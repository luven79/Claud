# chodfin.py [zapis] : zkontrolované posuny os chodníků podle ortofota + ruční opravy -> klíč 'ox' v zlin_sirky.json
# ox = [[id cesty, x0, z0 (počátek pro kontrolu), nová třída|0, nová šířka|0, [osa, …]], …]; prázdný seznam = cesta tam není
import json,sys,numpy as np
from shapely.geometry import LineString
P=json.loads(json.loads(open('cst.txt').read()[5:]));PI={p[0]:p for p in P}
D=np.load('chodos.npz');Q,I=D['Q'],D['I'];F=np.load('chodos_off.npy');V=json.load(open('chodos_v.json'))
OKV={325,3860,5180,2262,2303}                       # velký posun, na výřezu ověřený
NE={2823,4993,1118,1964,1370,2532,2465,8605,9128,2023,5504,1798,3048,7784,9427,8324,1836,4639,676,6751,5501,3713,1565,4383,4885,4550,565,126,4691,2706.5,387.5,8634,1173,1214,5602,5642,4438,4506,4224.5,5978,9142,3254,1444,3806.5}
run={}
for v in V:
    if v[6]!='posun' or v[0]<9 or v[1] in NE:continue
    if abs(v[7])>2.45 and v[1] not in OKV:continue
    if abs(v[7])<.3:continue
    run.setdefault(v[1],[]).append((v[4],v[5]))
off={int(r[0]):r[2] for r in F};OUT={};tot=0
def simp(p,e=.1):return np.round(np.array(LineString(p).simplify(e).coords),2).ravel().tolist()
for i,rs in run.items():
    m=np.flatnonzero(I[:,0]==i);s=I[m][:,1];o=np.full(len(m),np.nan)
    for a,b in rs:
        f=(s>=a)&(s<=b);x=np.array([off[k] for k in m[f]])
        if np.abs(x).max()>4.9:continue
        md=np.convolve(np.pad(x,4,mode='edge'),np.ones(9)/9,'valid');o[f]=md;tot+=f.sum()
    ix=np.flatnonzero(np.isfinite(o))
    if not len(ix):continue
    r=np.zeros(len(m))
    for q in range(len(m)):
        if np.isfinite(o[q]):r[q]=o[q];continue
        l=ix[ix<q];h=ix[ix>q];a=l[-1] if len(l) else None;b=h[0] if len(h) else None
        if a is not None and b is not None and b-a<40:t=(q-a)/(b-a);r[q]=o[a]*(1-t)+o[b]*t
        else:
            wa=max(0,1-(q-a)/8) if a is not None else 0;wb=max(0,1-(b-q)/8) if b is not None else 0;r[q]=o[a]*wa if wa>=wb and a is not None else (o[b]*wb if b is not None else 0)
    L=np.array(PI[i][4]).reshape(-1,2);cum=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]
    # vrcholy původní osy + vzorky v posunutých úsecích
    W=[(s[k],Q[m[k],0]+Q[m[k],2]*r[k],Q[m[k],1]+Q[m[k],3]*r[k]) for k in range(len(m)) if abs(r[k])>.02]
    for c,p in zip(cum,L):
        k=int(np.argmin(abs(s-c)))
        if abs(r[k])<=.02 or c in(0,cum[-1]) :W.append((c,p[0]+Q[m[k],2]*r[k],p[1]+Q[m[k],3]*r[k]))
    W.sort();OUT[i]=[0,0,[simp([(x,z) for _,x,z in W])]]
def dl(*a):
    for i in a:OUT[i]=[0,0,[]]
def nw(i,*l,c=0,w=0):OUT[i]=[c,w,list(map(list,l))]
def sh(i,dx,dz,x0=-1e9,x1=1e9,c=0,w=0):
    L=np.array(PI[i][4]).reshape(-1,2).astype(float);f=(L[:,0]>=x0)&(L[:,0]<=x1);L[f]+=(dx,dz);OUT[i]=[c,w,[np.round(L,2).ravel().tolist()]]
# travnaté pěšiny v zahrádkách: na ortofotu tráva, žádná zpevněná cesta
dl(126,133,134,135,140,141,143,146,148,9102,9107,9114,9115,9116,9117,9118,9119,9120,9121,9160)
dl(565,5978,5096,4509,1470,3851,3853,3854,3765,7773)
for i in(5646,7786,8797,8664):
    a=OUT.get(i,[0,0,[PI[i][4]]]);OUT[i]=['path',1.4,a[2]]
nw(5602,[2853.6,264.6,2859,262.4,2865,262.6,2877,268,2898,282,2924,304,2948,324,2976,350,2998,371,3006,379,3013,379.4],c='path',w=1.6)
nw(5642,[3034.5,357,3041,361.5,3046.8,367.9,3050.6,372.3,3054.2,375.4,3061.9,379.7,3068.4,383.5,3078,385.7,3088,386,3100,389,3120,398,3144,408,3160,420,3174.4,429.9],[3077,401,3060,405,3040,414,3024,426,3014,442,3012.4,456,3018,468,3032,475,3052,478,3076,478,3088,472,3096,456,3095,440,3088,422,3077,401,3082.4,387],c='path',w=1.7)
nw(1444,[-289.3,-1247,*PI[1444][4][6:]]);nw(7972,[-6086.7,2216,-6092.2,2197.5]);nw(7908,[-6025.3,2648.4,-6021,2661.4,-6014.8,2678.3]);nw(8036,[-5986.2,2469,-5978.4,2491.5,-5976.2,2498.3])
sh(1392,1.2,0);sh(2216,2,-.3);nw(3850,[232.7,530.4,232,533.7,231.9,536.1])
def cut(i,a,b=None):
    l=PI[i][4];k=[j for j in range(0,len(l),2) if abs(l[j]-a[0])<.1 and abs(l[j+1]-a[1])<.1][0]
    if b is None:return l[:k+2]
    q=[j for j in range(0,len(l),2) if abs(l[j]-b[0])<.1 and abs(l[j+1]-b[1])<.1][0];return l[q:]
nw(1173,cut(1173,(-15.72,-1486.09)));nw(4438,cut(4438,(1316.06,641)));nw(3872,cut(3872,(0,0),(129.33,134.2)) if 0 else [q for q in PI[3872][4][6:]])
nw(1214,[-103,-1366.3,-95.7,-1373.8,-91.2,-1382.1,-82.7,-1382.4,-74.5,-1354.1,-65.3,-1337,-62.2,-1328.5,-61.2,-1324,-61,-1312,-60.8,-1304.5,-58.9,-1303.9])
nw(3772,PI[3772][4][12:]);nw(3757,[-103.4,313.9,-102.6,318.8,-102.4,326.1,-102.3,365.1,-102.1,369.2,-101,372.2,-99.8,373.7,-98.3,374.5]);nw(3770,PI[3770][4][20:])
sh(2493,-.55,-.8,-443,-420)
l=PI[4550][4];pts=np.array(l).reshape(-1,2);print('4550',[(k,*p) for k,p in enumerate(pts) if p[0]>1225])
k0=[k for k,p in enumerate(pts) if abs(p[0]-1231.33)<.1][0];k1=[k for k,p in enumerate(pts) if p[0]>1290 and p[1]<-543][0]
nw(4550,pts[:k0].ravel().tolist(),pts[k1+2:].ravel().tolist())
# u #5093 vede chodník u vozovky, ne živým plotem
sh(5093,.75,-1.4,1925,2092)
O=[[i,PI[i][4][0],PI[i][4][1],*a] for i,a in sorted(OUT.items())]
print(len(O),'cest,',tot,'m posunuto; smazáno',sum(not a[5] for a in O),'; bajtů',len(json.dumps(O,separators=(',',':'))));json.dump(O,open('ox.json','w'),separators=(',',':'))
if 'zapis' in sys.argv:
    f='/home/user/Claud/zlin3d/zlin_sirky.json';S=json.load(open(f));S['ox']=O;json.dump(S,open(f,'w'),separators=(',',':'),ensure_ascii=False)
