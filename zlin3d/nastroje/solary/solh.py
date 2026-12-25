"""solh.py: na velkých plochých střechách, kde už nějaké solární pole je, najde znovu celá pole z ortofota (12,5 cm) v osách budovy.
Posun střechy na ortofotu (náklon snímku) se zjistí přiložením obrysu ke hranám. Výstup solh.json {budova:[[x,z,w,h,uhel,f]..]} a kontrolní solh_N.png"""
import json,math,sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from recto import rec,S
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'];P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))['p']
V=json.load(open(S+'solh_vyr.json')) if len(sys.argv)>1 else []
def inp(r,x,z):
    c=False;n=len(r)//2
    for a in range(n):
        x1,z1,x2,z2=r[2*a],r[2*a+1],r[(2*a+2)%(2*n)],r[(2*a+3)%(2*n)]
        if (z1>z)!=(z2>z) and x<(x2-x1)*(z-z1)/(z2-z1)+x1:c=not c
    return c
G={}
B=[(i,b[4][0]) for i,b in enumerate(D) if b and b[4]]
bb=[(i,r,min(r[::2]),max(r[::2]),min(r[1::2]),max(r[1::2])) for i,r in B]
for k,e in enumerate(P):
    x,z=e[0]/10,e[1]/10
    for i,r,x0,x1,z0,z1 in bb:
        if x0<x<x1 and z0<z<z1 and inp(r,x,z):G.setdefault(i,[]).append(k);break
def ar(r):return abs(sum(r[2*a]*r[(2*a+3)%len(r)]-r[(2*a+2)%len(r)]*r[2*a+1] for a in range(len(r)//2)))/2
def osa(r):
    n=len(r)//2;b=max(range(n),key=lambda a:math.hypot(r[(2*a+2)%(2*n)]-r[2*a],r[(2*a+3)%(2*n)]-r[2*a+1]));a=math.atan2(r[(2*b+3)%(2*n)]-r[2*b+1],r[(2*b+2)%(2*n)]-r[2*b])
    while a>math.pi/4:a-=math.pi/2
    while a<=-math.pi/4:a+=math.pi/2
    return a
SKIP={1359,1418,2532,2630,2880,3215,7665}
out={};sh=[]
K=8
for i,ks in sorted(G.items(),key=lambda q:-ar(D[q[0]][4][0])):
    r=D[i][4][0];A=ar(r)
    if A<250 or i in SKIP:continue
    a=osa(r);cx=(min(r[::2])+max(r[::2]))/2;cz=(min(r[1::2])+max(r[1::2]))/2;c,s=math.cos(a),math.sin(a)
    U=[(r[2*q]-cx)*c+(r[2*q+1]-cz)*s for q in range(len(r)//2)];W=[-(r[2*q]-cx)*s+(r[2*q+1]-cz)*c for q in range(len(r)//2)]
    w=2*max(map(abs,U))+16;h=2*max(map(abs,W))+16
    im=rec(cx,cz,a,w,h,K).astype(float);H,Wd=im.shape[:2];L=im.mean(2)
    g=nd.gaussian_filter(L,1.2);gu=np.abs(nd.sobel(g,1));gv=np.abs(nd.sobel(g,0));gu=np.minimum(gu,60);gv=np.minimum(gv,60)
    # posun obrysu
    pts=[]
    for q in range(len(U)):
        q2=(q+1)%len(U);d=math.hypot(U[q2]-U[q],W[q2]-W[q])
        if d<4:continue
        for t in np.arange(.5,d,.5):pts.append((U[q]+(U[q2]-U[q])*t/d,W[q]+(W[q2]-W[q])*t/d,abs(U[q2]-U[q])>abs(W[q2]-W[q])))
    pts=np.array(pts);best=(-1,0,0);mh=max(D[i][0],4)
    for dx in np.arange(-1,4.1,.25):
        for dz in np.arange(-7,1.6,.25):
            if math.hypot(dx,dz)>.33*mh+1.2:continue
            du=dx*c+dz*s;dv=-dx*s+dz*c
            X=np.clip(((pts[:,0]+du+w/2)*K).astype(int),0,Wd-1);Y=np.clip(((pts[:,1]+dv+h/2)*K).astype(int),0,H-1)
            sc=np.where(pts[:,2]>0,gv[Y,X],gu[Y,X]).mean()-.35*math.hypot(dx,dz)
            if sc>best[0]:best=(sc,dx,dz)
    _,dx,dz=best;du=dx*c+dz*s;dv=-dx*s+dz*c
    m=Image.new('1',(Wd,H));ImageDraw.Draw(m).polygon([((U[q]+du+w/2)*K,(W[q]+dv+h/2)*K) for q in range(len(U))],fill=1);m=nd.binary_erosion(np.array(m),iterations=4)
    ref=[]
    for k in ks:
        e=P[k]
        u=(e[0]/10-cx)*c+(e[1]/10-cz)*s;v=-(e[0]/10-cx)*s+(e[1]/10-cz)*c;t=abs(math.cos(math.radians(e[4]/10)-a))>.7;ew,eh=(e[2]/10,e[3]/10) if t else (e[3]/10,e[2]/10)
        q=im[max(0,int((v-eh*.4+h/2)*K)):int((v+eh*.4+h/2)*K),max(0,int((u-ew*.4+w/2)*K)):int((u+ew*.4+w/2)*K)].reshape(-1,3)
        if len(q):ref.append(q)
    if not ref:continue
    ref=np.median(np.concatenate(ref),0);sm=nd.uniform_filter(im,(5,5,1))
    if not m.any():continue
    roof=np.median(sm[m&(sm.mean(2)>ref.mean()+25)],0) if (m&(sm.mean(2)>ref.mean()+25)).any() else np.array([150,150,150.])
    dd=roof-ref;t=((sm-ref)@dd)/(dd@dd);blu=sm[:,:,2]-sm[:,:,0];rb=ref[2]-ref[0]
    M=(t<.42)&(t>-.45)&(blu>rb-14)&m
    M=nd.binary_closing(M,np.ones((5,5)));M=nd.binary_opening(M,np.ones((9,9)));M&=m
    R=[];MM=M.copy()
    # nenasytně největší obdélníky v síti 0,25 m
    st=2;N=MM[:H//st*st,:Wd//st*st].reshape(H//st,st,Wd//st,st).mean((1,3))>.5
    for _ in range(60):
        hh=np.zeros(N.shape[1],int);bst=(0,)
        for y in range(N.shape[0]):
            hh=np.where(N[y],hh+1,0);stk=[]
            for x in range(len(hh)+1):
                hv=hh[x] if x<len(hh) else 0;x0=x
                while stk and stk[-1][1]>=hv:
                    x0,h0=stk.pop();
                    if h0*(x-x0)>bst[0] and h0>=4 and x-x0>=4:bst=(h0*(x-x0),x0,x,y-h0+1,y+1)
                if hv:stk.append((x0,hv))
        if bst[0]<44:break
        _,x0,x1,y0,y1=bst;N[y0:y1,x0:x1]=0;R.append([x0*st/K-w/2,x1*st/K-w/2,y0*st/K-h/2,y1*st/K-h/2])
    # ověření mřížky: uvnitř panelů je pravidelný rastr rámečků (rozptyl jasu), stín je hladký
    Q=[]
    for u0,u1,v0,v1 in R:
        q=L[int((v0+.2+h/2)*K):int((v1-.2+h/2)*K),int((u0+.2+w/2)*K):int((u1-.2+w/2)*K)]
        if q.size<40:continue
        hp=(q-nd.uniform_filter(q,9)).std()
        if hp>3.2:Q.append([u0,u1,v0,v1])
    if not Q:continue
    res=[]
    for u0,u1,v0,v1 in Q:
        u=(u0+u1)/2-du;v=(v0+v1)/2-dv;res.append([round((cx+u*c-v*s)*10),round((cz+u*s+v*c)*10),round((u1-u0)*10),round((v1-v0)*10),round(math.degrees(a)*10)])
    old=sum(P[k][2]*P[k][3] for k in ks)/100;new=sum((q[1]-q[0])*(q[3]-q[2]) for q in Q)
    out[i]=dict(p=res,k=ks,old=round(old),new=round(new),sh=[dx,dz],A=round(A))
    o=Image.fromarray(im.astype('uint8'));d=ImageDraw.Draw(o)
    d.polygon([((U[q]+du+w/2)*K,(W[q]+dv+h/2)*K) for q in range(len(U))],outline='#0f0')
    for u0,u1,v0,v1 in Q:d.rectangle([(u0+w/2)*K,(v0+h/2)*K,(u1+w/2)*K,(v1+h/2)*K],outline='#f0f')
    f=min(460/o.width,300/o.height);o=o.resize((int(o.width*f),int(o.height*f)));ImageDraw.Draw(o).text((3,3),f'{i} {old:.0f}->{new:.0f} {dx},{dz}',fill='#ff0');sh.append(o)
json.dump(out,open(S+'solh.json','w'));print(len(out),'budov',sum(q['old'] for q in out.values()),'->',sum(q['new'] for q in out.values()),'m2')
for p in range(0,len(sh),24):
    T=Image.new('RGB',(4*465,6*305))
    for n,o in enumerate(sh[p:p+24]):T.paste(o,(n%4*465,n//4*305))
    T.save(S+f'solh_{p//24}.png')
print(len(sh))
