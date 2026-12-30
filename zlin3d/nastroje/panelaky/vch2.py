import json,sys,numpy as np
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import osy73m as M;M.init()
d=json.loads(json.loads(open('nem3/cd.txt').read()[5:]));T=d['T'];R=d['R'];E0=json.load(open('nem3/vch0.json'))
def zarezy(t):
    r=t[4];n=len(r)//2;P=[(r[2*k],r[2*k+1]) for k in range(n)];P=[p for k,p in enumerate(P) if ((p[0]-P[k-1][0])**2+(p[1]-P[k-1][1])**2)**.5>.35];n=len(P)
    ar=sum(P[k][0]*P[(k+1)%n][1]-P[(k+1)%n][0]*P[k][1] for k in range(n));sg=1 if ar>0 else -1
    cr=lambda a,b,c:((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))*sg
    out=[]
    for k in range(n):
        a,b,c,e=P[k-1],P[k],P[(k+1)%n],P[(k+2)%n];L=((c[0]-b[0])**2+(c[1]-b[1])**2)**.5
        if cr(a,b,c)<-.3 and cr(b,c,e)<-.3:
            nx,nz=(c[1]-b[1])/L*sg,-(c[0]-b[0])/L*sg;out.append((round((b[0]+c[0])/2,1),round((b[1]+c[1])/2,1),round(nx,2),round(nz,2),round(L,1)))
    return out
A=[(t[0],t[1])+q for t in T for q in zarezy(t)]
import collections
print(len(A),collections.Counter((a[1],collections.Counter(b[0] for b in A)[a[0]]) for a in A),[t[0] for t in T if len(zarezy(t))!=2])
json.dump(A,open('nem3/zar.json','w'))
new=[a for a in A if not any(e[0]==a[0] and abs(e[2]-a[2])<1.2 and abs(e[3]-a[3])<1.2 for e in E0)];print('nove',len(new),new)
V=[tuple(E0[k]) for k in (24,25,26,30,61,67,68,75,81,102,107,109,111,115,133)]+[a[:6] for a in new]
json.dump(V,open('nem3/V2.json','w'));n=440;S=22*1.27
for p in range(0,len(V),16):
    im=Image.new('RGB',(4*n,4*n))
    for k,(i,ty,x,z,nx,nz) in enumerate(V[p:p+16]):
        cx,cz=x+nx*11,z+nz*11;g=(np.arange(n)+.5)/n*S-S/2;X,Z=np.meshgrid(cx+g,cz+g);C=np.asarray(M.smp(X,Z)).reshape(n,n,3).astype(float)
        L=C.mean(2);lo=np.percentile(L,3);C=np.clip(C-lo*.8,1,255);dark=np.median(L)<75;C=255*(C/(150 if dark else 235)).clip(0,1)**(.6 if dark else .7)
        t=Image.fromarray(np.clip(C,0,255).astype('uint8'));D=ImageDraw.Draw(t);f=n/S;U=lambda a,b:((a-cx)*f+n/2,(b-cz)*f+n/2)
        for j,c,w,l in R:D.line([U(l[q],l[q+1]) for q in range(0,len(l),2)],fill=(255,0,255) if c in('footway','path','steps','cycleway','pedestrian') else (0,255,255),width=1)
        a=U(x,z);D.ellipse([a[0]-4,a[1]-4,a[0]+4,a[1]+4],outline=(255,0,0),width=2);D.text((4,4),f'{p+k}: {i}',fill=(255,255,0))
        im.paste(t,(k%4*n,k//4*n))
    im.save(f'nem3/W{p//16}.jpg',quality=88)
