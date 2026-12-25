"""Hřiště a parkoviště, která podle povrchového laseru (DMP) leží na desce/plošině jinak vysoko, než říká holý terén (DMR)."""
import numpy as np,json
from scipy import ndimage as nd
class Path:
    def __init__(s,r):s.r=r
    def contains_points(s,q):
        c=np.zeros(len(q),bool);x,z=q[:,0],q[:,1]
        for (a,b),(d,e) in zip(s.r,np.roll(s.r,-1,0)):
            if b!=e:c^=((b>z)!=(e>z))&(x<(d-a)*(z-b)/(e-b)+a)
        return c
S='/tmp/claude-0/s/296628641854/scratchpad/';T={};G=np.load(S+'t5/G0.npy')
def dsm(x,z):
    a=((x+3500)//1250).astype(int);b=((z+6800)//1250).astype(int);o=np.full(len(x),np.nan)
    for k in set(zip(a.tolist(),b.tolist())):
        if k not in T:
            try:T[k]=np.load(S+('mal/' if k[0]<0 else '')+f'dsm/{k[0]}_{k[1]}.npy')/100
            except Exception:T[k]=None
        if T[k] is None:continue
        l=(a==k[0])&(b==k[1]);o[l]=T[k][(z[l]+6800-k[1]*1250).astype(int).clip(0,1249),(x[l]+3500-k[0]*1250).astype(int).clip(0,1249)]
    return o
off=[];R=[]
for t,i,r in json.loads(json.loads(open(S+'plo.txt').read()[5:])):
    if None in r:continue
    r=np.array(r).reshape(-1,2);a,b=r.min(0);c,d=r.max(0)
    if (c-a)*(d-b)<60 or (c-a)*(d-b)>6e4 or t==2:continue
    gx,gz=np.meshgrid(np.arange(a+.5,c),np.arange(b+.5,d));gx,gz=gx.ravel(),gz.ravel();m=Path(r).contains_points(np.c_[gx,gz]);gx,gz=gx[m],gz[m]
    if len(gx)<30:continue
    y=dsm(gx,gz);g=nd.map_coordinates(G,[(gz+6800)/2-.5,(gx+7250)/2-.5],order=1);k=~np.isnan(y)
    if k.sum()<30:continue
    e=y[k]-g[k];M=np.c_[np.ones(k.sum()),gx[k]-gx.mean(),gz[k]-gz.mean()];w=np.ones(k.sum())
    for _ in range(12):q=np.linalg.lstsq(M*w[:,None],y[k]*w,rcond=None)[0];w=1/(1+((y[k]-M@q)/.15)**2)
    in_=abs(y[k]-M@q)<.2;off.append(np.median(e));dif=(g[k]-y[k])[in_]
    R.append((t,i,round(gx.mean()),round(gz.mean()),k.sum(),in_.mean(),np.percentile(abs(dif),90) if in_.any() else 0,np.median(-dif) if in_.any() else 0,np.hypot(*q[1:]),q[0]))
print('medián DMP-DMR',np.median(off))
for r in sorted(R,key=lambda r:-r[6]):
    if r[5]>.6 and r[6]>.6:print('hřiště' if r[0]==1 else 'parkoviště',*r[1:5],'rovných %.2f odchylka DMR %.2f medián %.2f sklon %.3f výška %.1f'%r[5:])
print('hřiště: medián DMP-DMR u rovných', np.median([r[7] for r in R if r[0]==1 and r[5]>.95 and r[6]<.35]))
def tab(x0,x1,z0,z1,s=2,t=1):
    xs=np.arange(x0,x1,s);print('        '+' '.join('%5d'%x for x in xs))
    for z in range(z0,z1,t):print('%6d  '%z+' '.join('%5.1f'%v for v in dsm(xs+.5,np.full(len(xs),z+.5))));print('   dmr  '+' '.join('%5.1f'%G[int((z+.5+6800)/2),int((x+.5+7250)/2)] for x in xs))
tab(338,364,-1514,-1490,2,2);tab(2446,2480,1592,1632,2,3)
# hřiště na násypu nebo desce: přesná výška z DMP (o 0,13 m níž) se zapíše do podkladu terénu
O=[(int(r[1]),None) for r in R if r[0]==1 and r[5]>.8 and r[6]>.6 and r[8]<.03 and r[1] not in(330,319,334,517)]
PL={q[1]:q[2] for q in json.loads(json.loads(open(S+'plo.txt').read()[5:])) if q[0]==1};HD=[]
for i,_ in O:
    r=next(r for r in R if r[0]==1 and r[1]==i);HD.append([PL[i],round(float(r[9])-.13,2)]);print('hřiště z DMP',i,r[2:4],HD[-1][1],'rozdíl %.2f'%r[6])
HD+=[[[351.6,-1246.9,383,-1246.9,383,-1233.4,351.6,-1233.4],87.42]]
json.dump(HD,open(S+'t5/hrdes.json','w'))
