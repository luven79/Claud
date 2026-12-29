"""parz3.py [zapis] – nízká zeleň (laser do 1,4 m) uvnitř parkovišť: vnitřní ostrůvky = zvýšený trávník s obrubníkem (SIR.pi), zeleň u kraje = výřez z asfaltu (SIR.pe). parzv.json = ručně vyřazená parkoviště"""
import json,numpy as np,cv2,os,sys
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
a_=sys.argv;src=open('chst0.py').read();i=src.index('N=1250;c={}');exec(src[i:src.index('gr=lambda')],{**globals(),'S':'/tmp/claude-0/s/296628641854/scratchpad/'},globals()) if 0 else None
S_='/tmp/claude-0/s/296628641854/scratchpad/';ns={'np':np,'os':os,'S':S_};exec(src[i:src.index('gr=lambda')],ns);dsm=ns['dsm']
Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'));M=np.load('hrM.npy',mmap_mode='r');O=np.load('or05.npy',mmap_mode='r');G=np.load('t5/Gz.npy',mmap_mode='r');SR=np.load('skR.npy',mmap_mode='r');SB=np.load('skB.npy',mmap_mode='r');print(SR.shape,SB.shape)
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);S=np.array(json.load(open(Z+'zlin_znaceni.json'))['s']).reshape(-1,8)[:,:4]/20
R={};T=300;TI=[];V=json.load(open('parzv.json')) if os.path.exists('parzv.json') else [];PI=[];PE=[]
for n,p in enumerate(D['pk']):
    pp=p;p=np.array(p,float).reshape(-1,2);x0,z0=np.floor(p.min(0)-3);x1,z1=np.ceil(p.max(0)+3);x0=max(x0,-7250);z0=max(z0,-6800);x1=min(x1,4000);z1=min(z1,3200);w,h=int((x1-x0)*2),int((z1-z0)*2);i0=int((z0+6800)*2);j0=int((x0+7250)*2)
    if w<4 or h<4 or n in V:continue
    f=lambda q:((np.asarray(q,float).reshape(-1,2)-[x0,z0])*2*16).round().astype('i4')
    m=(np.array(M[i0:i0+h,j0:j0+w])>0).astype('u1');h,w=m.shape;K=np.zeros((h,w),'u1');cv2.fillPoly(K,[f(p)],1,8,4)
    if (m&K).sum()<20:continue
    X,Y=np.meshgrid(x0+.25+np.arange(w)*.5,z0+.25+np.arange(h)*.5);hh=dsm(X-.75,Y+.35)-224.4413 if 0 else dsm(X-.75,Y+.35)
    g=G[np.clip(((Y+6800)/2).astype(int),0,4999),np.clip(((X+7250)/2).astype(int),0,5624)];dh=np.nan_to_num(hh-g,nan=0.)
    if abs(np.median(dh[K>0]))>50:dh=dh-(-224.4413 if np.median(dh[K>0])<0 else 224.4413)
    low=(dh<1.4).astype('u1')
    C=np.zeros_like(K);q=A[(A[:,0]/10>x0-3)&(A[:,0]/10<x1+3)&(A[:,1]/10>z0-3)&(A[:,1]/10<z1+3)]
    for x,z,a,_ in q:
        u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);v=np.array([-u[1],u[0]]);c=np.array([x/10,z/10]);cv2.fillPoly(C,[f([c+u*2.6+v*1.2,c+u*2.6-v*1.2,c-u*2.6-v*1.2,c-u*2.6+v*1.2])],1,8,4)
    for l in S[(S[:,0]>x0)&(S[:,0]<x1)&(S[:,1]>z0)&(S[:,1]<z1)]:cv2.line(C,tuple(int(v) for v in f(l[:2])[0]),tuple(int(v) for v in f(l[:2]+l[2:])[0]),1,2,8,4)
    bad=C|(np.array(SR[i0:i0+h,j0:j0+w])>0)|(np.array(SB[i0:i0+h,j0:j0+w])>0)
    g=(m&low&(1-bad)).astype('u1');g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((3,3),'u1'))&m&(1-bad);g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(3,3)))
    k,lb,s,_=cv2.connectedComponentsWithStats(g,connectivity=4);ok=np.zeros_like(g);im=np.array(O[i0:i0+h,j0:j0+w]).astype('f4')
    for c in range(1,k):
        b=lb==c;a=(b&(K>0)).sum()/4
        if a<8:continue
        d=cv2.dilate(b.astype('u1'),np.ones((9,9)));o_=(d>0)&(~b)&(m==0)&(C==0);cc=np.median(im[b],0);gi=(2*cc[1]-cc[0]-cc[2])/(cc.sum()+6);go=0
        if o_.sum()>12:co=np.median(im[o_],0);go=(2*co[1]-co[0]-co[2])/(co.sum()+6)
        if gi<.045 or gi-go<.03:continue
        ok[b]=1
    if ok.sum()<28:continue
    f2=cv2.GaussianBlur(cv2.resize(ok*255,None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR),(0,0),4);cs,hi=cv2.findContours((f2>127).astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);r=[]
    for ci,c in enumerate(cs):
        if hi[0][ci][3]>=0 or cv2.contourArea(c)/64<6:continue
        e=cv2.approxPolyDP(c,2.4,True)[:,0]
        if len(e)<3:continue
        q=Polygon([(x/8+x0,y/8+z0) for x,y in e]).buffer(0)
        for hh_,c2 in zip(hi[0],cs):
            if hh_[3]==ci and cv2.contourArea(c2)/64>4:
                e=cv2.approxPolyDP(c2,2.4,True)[:,0]
                if len(e)>2:q=q.difference(Polygon([(x/8+x0,y/8+z0) for x,y in e]).buffer(0))
        r+=[t for t in getattr(q,'geoms',[q]) if t.area>6]
    P=Polygon(p).buffer(0);inn=[];edg=[]
    for t in r:
        u=t.intersection(P)
        if u.is_empty or u.area<6:continue
        if P.exterior.distance(t)>.5 and t.within(P) and not t.interiors:inn.append(t)
        else:edg.append(t)
    if not inn and not edg:continue
    for t in inn:PI.append([round(v,2) for q in list(t.exterior.coords)[:-1] for v in q])
    if edg:
        Q=P.difference(unary_union([t.buffer(.02) for t in edg]));Q=Q.buffer(-.35,join_style=2).buffer(.35,join_style=2).intersection(P);L=[t for t in getattr(Q,'geoms',[Q]) if t.geom_type=='Polygon' and t.area>5];O2=[]
        while L:   # rozříznout díry
            t=L.pop()
            if t.interiors:
                c=t.interiors[0].centroid;b=t.bounds;L+=[y for y in getattr(t.intersection(box(b[0]-1,b[1]-1,c.x,b[3]+1)),'geoms',[t.intersection(box(b[0]-1,b[1]-1,c.x,b[3]+1))]) if y.geom_type=='Polygon' and y.area>.2]+[y for y in getattr(t.intersection(box(c.x,b[1]-1,b[2]+1,b[3]+1)),'geoms',[t.intersection(box(c.x,b[1]-1,b[2]+1,b[3]+1))]) if y.geom_type=='Polygon' and y.area>.2]
            else:O2.append([round(v,2) for q in list(t.simplify(.08).exterior.coords)[:-1] for v in q])
        PE.append([pp[0],pp[1],O2])
    R[n]=(inn,edg);TI.append((n,sum(t.area for t in inn+edg),x0,z0,x1,z1))
json.dump({'pi':PI,'pe':PE},open('parz3.json','w'));print(len(R),'parkovišť; ostrůvků',len(PI),'výřezů',len(PE),'m2',round(sum(t[1] for t in TI)),'bodů',sum(map(len,PI))//2,sum(len(q) for e in PE for q in e[2])//2)
if a_[1:]==['zapis']:
    s=json.load(open(Z+'zlin_sirky.json'));s['pi']=PI;s['pe']=PE;json.dump(s,open(Z+'zlin_sirky.json','w'),ensure_ascii=False,separators=(',',':'))
TI.sort(key=lambda t:-t[1])
for s0 in range(0,len(TI),30):
    W=np.zeros((5*T,6*T,3),'u1')
    for q,(n,a,x0,z0,x1,z1) in enumerate(TI[s0:s0+30]):
        h=max(x1-x0,z1-z0)/2;cx,cz=(x0+x1)/2,(z0+z1)/2;i0=int((cz-h+6800)*2);j0=int((cx-h+7250)*2);N=int(h*4);I=np.zeros((N,N,3),'u1');a0=np.array(O[max(0,i0):i0+N,max(0,j0):j0+N]);I[max(0,-i0):max(0,-i0)+a0.shape[0],max(0,-j0):max(0,-j0)+a0.shape[1]]=a0
        I=np.clip(255*(I/255.)**.55,0,255).astype('u1')[...,::-1];I=cv2.resize(I,(T,T),interpolation=cv2.INTER_AREA if N>T else cv2.INTER_CUBIC);g=lambda r:((np.asarray(r).reshape(-1,2)-[cx-h,cz-h])/(2*h)*T*16).round().astype('i4')
        cv2.polylines(I,[g(D['pk'][n])],True,(255,120,0),1,8,4)
        for k,c in ((0,(0,0,255)),(1,(0,255,255))):
            for r in R[n][k]:
                for rr in [r.exterior,*r.interiors]:cv2.polylines(I,[g(rr.coords)],True,c,1,8,4)
        cv2.putText(I,f'{n}: {cx:.0f},{cz:.0f} {a:.0f}',(3,12),0,.4,(0,255,0),1);W[q//6*T:q//6*T+T,q%6*T:q%6*T+T]=I
    cv2.imwrite(f'pzl_{s0//30}.jpg',W,[1,88])
