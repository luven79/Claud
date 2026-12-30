import json,sys,numpy as np
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import osy73m as M;M.init()
d=json.loads(json.loads(open('nem3/cd.txt').read()[5:]));T=d['T'];print(len(T),[t[1] for t in T].count(1),len(d['R']),d['n'])
s=11;N=20;tiles=[]
def dvere(t):
    r=t[4];n=len(r)//2;out=[]
    ar=sum(r[2*k]*r[(2*k+3)%len(r)]-r[(2*k+2)%len(r)]*r[2*k+1] for k in range(n));sg=1 if ar>0 else -1
    for k in range(n):
        ax,az,bx,bz=r[2*k],r[2*k+1],r[(2*k+2)%len(r)],r[(2*k+3)%len(r)];L=((bx-ax)**2+(bz-az)**2)**.5
        if L<.3:continue
        nx,nz=(bz-az)/L*sg,-(bx-ax)/L*sg;mx,mz=(ax+bx)/2,(az+bz)/2
        if t[1]==1:
            if abs(nx)>.7 and 7<L<9.2:out.append((mx,mz,nx,nz))
        elif abs(nz)>.7 and 1.9<L<4.6 and abs(mz-t[3])<9.5 and abs(mx-t[2])<3.4:out.append((mx,mz,nx,nz))
    return out
E=[]
for t in T:
    for q in dvere(t):E.append((t[0],t[1])+tuple(round(v,1) for v in q))
print(len(E));json.dump(E,open('nem3/vch.json','w'))
R=d['R'];S=22
for p in range(0,len(E),20):
    im=Image.new('RGB',(5*360,4*360))
    for k,(i,ty,x,z,nx,nz) in enumerate(E[p:p+20]):
        cx,cz=x+nx*11,z+nz*11;n=360;g=(np.arange(n)+.5)/n*S-S/2;X,Z=np.meshgrid(cx+g*1.27,cz+g*1.27);C=np.asarray(M.smp(X,Z)).reshape(n,n,3).astype(float);lum=np.median(C[C.sum(2)<450]) if (C.sum(2)<450).any() else 120
        C=255*(C/255)**(.42 if lum<60 else .55);t=Image.fromarray(np.clip(C,0,255).astype('uint8'));D=ImageDraw.Draw(t);f=n/S/1.27;U=lambda a,b:((a-cx)*f+n/2,(b-cz)*f+n/2)
        for j,c,w,l in R:
            D.line([U(l[q],l[q+1]) for q in range(0,len(l),2)],fill=(255,0,255) if c in('footway','path','steps','cycleway','pedestrian') else (0,255,255),width=2)
        a=U(x,z);D.ellipse([a[0]-4,a[1]-4,a[0]+4,a[1]+4],outline=(255,0,0),width=2);D.text((4,4),f'{p+k}: {i}',fill=(255,255,0))
        for m in range(0,28,5):
            q=U(cx-14+m,cz-14);D.line([(q[0],0),(q[0],5)],fill=(255,255,0))
        im.paste(t,(k%5*360,k//5*360))
    im.save(f'nem3/V{p//20}.jpg',quality=88)
