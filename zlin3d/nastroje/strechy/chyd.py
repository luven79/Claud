"""chyd.py – chybějící díly budov (chyu.json) rozřízne podle laseru na pravoúhlé části s rovnou střechou -> chyd.json [číslo výchozí budovy, styl, obrys*10, výška*10, barva střechy]; list chyd.jpg"""
import json,math,numpy as np
from shapely.geometry import Polygon,box,LineString
from shapely.affinity import rotate
from shapely import contains_xy
from PIL import Image,ImageDraw
import osy73m as M;M.init()
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];G=np.load('t5/G0.npy')
dmr=lambda x,z:G[np.clip(((z+6800)/2).round().astype(int),0,G.shape[0]-1),np.clip(((x+7250)/2).round().astype(int),0,G.shape[1]-1)]
ST={11266:'panel',1389:'bata',11797:'obec',1027:'plain',8109:'panelak',7625:'obec',1304:'obec',6706:'house',253:'plain',7814:'plain',12685:'panelak',314:'plain'}
O=[];IM=[];PRAH={1027:1e9,11797:35}
def laser(P,e=.5):
    a,b,c,d=P.bounds;X,Z=np.meshgrid(np.arange(a+.25,c,.5),np.arange(b+.25,d,.5));q=P.buffer(-e);m=contains_xy(q if q.area>1 else P,X,Z);x,z=X[m],Z[m];return x,z,np.asarray(dsm(x-.75,z+.35),float),dmr(x,z)
for s,i,pa,a,h,sd,r in json.load(open('chyu.json')):
    if i not in ST or (s=='n')!=(i in(253,7814,314)):continue
    P=Polygon(np.array(r).reshape(-1,2))
    if i==1027:P=Polygon(np.array(json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'][1027][4][0]).reshape(-1,2))   # celá hala znovu
    o=np.array(P.minimum_rotated_rectangle.exterior.coords);e=np.diff(o,axis=0);k=np.argmax(np.hypot(*e.T));an=math.degrees(math.atan2(e[k,1],e[k,0]));c=P.centroid;Q=rotate(P,-an,origin=c)
    def rez(q,dep=0):
        """gilotinový řez s největším úbytkem součtu odchylek od mediánu"""
        w=rotate(q,an,origin=c);x,z,y,g=laser(w,.4)
        if len(y)<12 or dep>5:return[q]
        t=math.radians(-an);u=c.x+(x-c.x)*math.cos(t)-(z-c.y)*math.sin(t);v=c.y+(x-c.x)*math.sin(t)+(z-c.y)*math.cos(t);E=lambda y:np.minimum(np.abs(y-np.median(y)),4).sum() if len(y) else 0
        e0=E(y);B=None
        for ax,f in((0,u),(1,v)):
            lo,hi=(q.bounds[0],q.bounds[2]) if ax==0 else (q.bounds[1],q.bounds[3])
            for p in np.arange(lo+2.5,hi-2.4,.5):
                m=f<p
                if m.sum()<12 or (~m).sum()<12:continue
                g1=e0-E(y[m])-E(y[~m])
                if B is None or g1>B[0]:B=(g1,ax,p,abs(np.median(y[m])-np.median(y[~m])))
        if not B or B[0]<max(22,min(.22*e0,PRAH.get(i,90))) or B[3]<(.9 if np.median(y-g)<6 else 1.6):return[q]
        a0,b0,c0,d0=q.bounds;_,ax,p,_=B;H=(box(a0-1,b0-1,p,d0+1),box(p,b0-1,c0+1,d0+1)) if ax==0 else (box(a0-1,b0-1,c0+1,p),box(a0-1,p,c0+1,d0+1));R=[]
        for hh in H:
            t2=q.intersection(hh)
            for g2 in getattr(t2,'geoms',[t2]):
                if g2.geom_type=='Polygon' and g2.area>3:R+=rez(g2,dep+1)
        return R
    L=[];RZ=rez(Q)
    if i==11797:      # nízká spojka: kruhová část zvlášť
        from shapely.geometry import Point
        from shapely.ops import unary_union
        lo=[q for q in RZ if np.median((lambda t:t[2]-t[3])(laser(rotate(q,an,origin=c))))<6.5];K=rotate(Point(2493.5,166.5).buffer(7.6),-an,origin=c);U=unary_union(lo).buffer(.05);RZ=[q for q in RZ if q not in lo];PRAH[i]=8
        A=U.intersection(K);RZ.append(max(getattr(A,'geoms',[A]),key=lambda q:q.area))
        for q in getattr(U.difference(K),'geoms',[U.difference(K)]):
            if q.area>5:RZ+=rez(q)
    for q in RZ:
        w=rotate(q,an,origin=c).simplify(.12);x,z,y,g=laser(w);n=len(y)
        if n<4:continue
        yy=float(np.median(y));hh=yy-float(np.median(g));C=np.nan_to_num(M.smp(x,z)).astype(float);l=C.sum(1);C=C[l>=np.percentile(l,45)];col=[int(v) for v in np.median(C,0)]
        if hh<(3.5 if i==1389 else 2.2) or w.area<6:print('   vynechán díl',i,round(w.area),round(hh,1));continue
        if i==1027 and w.area>500:      # hala se třemi štíty: hřebeny napříč, úžlabí z laseru
            t=math.radians(-an);u=c.x+(x-c.x)*math.cos(t)-(z-c.y)*math.sin(t);k=np.arange(u.min(),u.max(),.5);pr=np.array([np.median(y[(u>=a)&(u<a+.5)]) for a in k]);print(np.round(pr-pr.min(),1).tolist())
            pk=[j for j in range(4,len(k)-4) if pr[j]==pr[max(0,j-9):j+10].min()];cu=[q.bounds[0]]+[k[j]+.25 for j in pk]+[q.bounds[2]];print('úžlabí',[round(v-cu[0],1) for v in cu])
            for a0,a1 in zip(cu,cu[1:]):
                if a1-a0<4:continue
                g2=q.intersection(box(a0,q.bounds[1]-1,a1,q.bounds[3]+1));w2=rotate(g2.buffer(-.6).buffer(.6,join_style=2),an,origin=c).simplify(.12);x2,z2,y2,_=laser(w2,.2);lo,hi=np.percentile(y2,4),np.percentile(y2,97);L.append((w2,float(lo),hh,col));O.append([i,ST[i],[round(v*10) for p in w2.exterior.coords[:-1] for v in p],round(lo*10),col,round(float((hi-lo)/(a1-a0)*2),3)])
            continue
        L.append((w,yy,hh,col));O.append([i if s=='b' else -i,ST[i],[round(v*10) for p in w.exterior.coords[:-1] for v in p],round(yy*10),col]);print(i,ST[i],'plocha',round(w.area),'výška',round(hh,1),'rozptyl',round(float(np.percentile(y,85)-np.percentile(y,15)),1),col)
    n=560;b=P.bounds;R=max(b[2]-b[0],b[3]-b[1])/2+4;cx,cz=(b[0]+b[2])/2,(b[1]+b[3])/2;g=(np.arange(n)+.5)/n*2*R-R;X,Z=np.meshgrid(cx+g,cz+g);C=np.nan_to_num(M.smp(X,Z)).astype(float);I=Image.fromarray((255*(np.clip(C,0,255)/255)**.55).astype('u1'));y=np.asarray(dsm(X.ravel()-.75,Z.ravel()+.35)).reshape(n,n)-dmr(X,Z);Y=Image.fromarray(np.clip(y*(255/max(6,np.percentile(y,99))),0,255).astype('u1')).convert('RGB')
    for J in(I,Y):
        d=ImageDraw.Draw(J)
        for w,yy,hh,_ in L:
            p=[((x-cx+R)/(2*R)*n,(z-cz+R)/(2*R)*n) for x,z in w.exterior.coords];d.line(p,fill=(255,0,0),width=2);t=w.representative_point();d.text(((t.x-cx+R)/(2*R)*n-8,(t.y-cz+R)/(2*R)*n-5),f'{hh:.1f}',fill=(255,255,0))
        d.text((2,2),str(i),fill=(0,255,255))
    IM.append(np.hstack([np.array(I),np.array(Y)]))
json.dump(O,open('chyd.json','w'));print(len(O))
if len(IM)%2:IM.append(np.zeros_like(IM[0]))
Image.fromarray(np.vstack([np.hstack(IM[k:k+2]) for k in range(0,len(IM),2)])).save('chyd.jpg',quality=85)
