# doplněk solb.py: samostatné řady panelů s mezerami a světlejší souvislá pole; sola/r{w}.json; původně: solární panely: pravidelná mřížka rámečků (1 × 1,7 m) v osách budovy; python3 solb.py w n -> sola/b{w}.json
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import sys,glob
from PIL import Image
from scipy import ndimage as NDI
import cv2
w,n=int(sys.argv[1]),int(sys.argv[2]);os.makedirs(S+'sola',exist_ok=True)
D=json.load(open(Z+'zlin.json'));B=[]
for i,b in enumerate(D['b']):
    if b[1]<90 and len(b[4][0])>=6:B.append((i,Polygon(np.array(b[4][0],float).reshape(-1,2))))
for fn,o in(('zlin_domy.json',100000),('zlin_doplnky.json',200000),('zlin_zapad.json',300000)):
    for i,e in enumerate(json.load(open(Z+fn))['n']):
        if len(e[0])>=6:B.append((o+i,Polygon(np.array(e[0],float).reshape(-1,2)/10)))
T={}
def tile(a,b):
    if (a,b) not in T:
        if len(T)>12:T.clear()
        f=S+f'hi/{a}_{b}.jpg';T[a,b]=cv2.imread(f)[:,:,::-1] if os.path.exists(f) else None
    return T[a,b]

P=.125;out=[]
PO=[]
for e in json.load(open(Z+'zlin_doplnky.json'))['p']:PO.append(Point(e[0]/10,e[1]/10).buffer(max(e[2],e[3])/20+.5))
PT=STRtree(PO)
def maxrect(m):
    H,W=m.shape;h=np.zeros(W+1,int);best=(0,)
    for y in range(H):
        h[:W]=np.where(m[y],h[:W]+1,0);st=[]
        for x in range(W+1):
            s=x
            while st and st[-1][1]>=h[x]:
                s0,hh=st.pop();A=hh*(x-s0)
                if A>best[0]:best=(A,s0,y-hh+1,x-s0,hh)
                s=s0
            st.append((s,h[x]))
    return best
def crop(cx,cz,an,W,H):   # výřez otočený o an (rad), W×H px po 0,125 m
    M=np.float32([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0]]);R=(abs(W*M[0,0])+abs(H*M[0,1]))/2*P+1,(abs(W*M[1,0])+abs(H*M[1,1]))/2*P+1
    x0,z0=cx-R[0],cz-R[1];w_,h_=int(2*R[0]/P)+1,int(2*R[1]/P)+1;im=np.zeros((h_,w_,3),np.uint8)
    for a in range(int(x0//250),int((cx+R[0])//250)+1):
        for b in range(int(z0//250),int((cz+R[1])//250)+1):
            t=tile(a,b)
            if t is None:continue
            X0=round((a*250-x0)/P);Y0=round((b*250-z0)/P);xs,ys=max(0,X0),max(0,Y0);xe,ye=min(w_,X0+2000),min(h_,Y0+2000)
            if xe>xs and ye>ys:im[ys:ye,xs:xe]=t[ys-Y0:ye-Y0,xs-X0:xe-X0]
    M[:,2]=[w_/2-(M[0,0]*W/2+M[0,1]*H/2),h_/2-(M[1,0]*W/2+M[1,1]*H/2)];return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def per(pr):   # síla pravidelných rámečků v průběhu jasu (0–1) a perioda
    pr=pr-nd.uniform_filter1d(pr,17,mode='nearest');n=len(pr)
    if n<16:return 0,0
    t=np.arange(n)*P;w_=np.hanning(n)+.15;pr=pr*w_;E=(pr**2).sum()+1e-6;best=(0,0)
    for p_ in(1.0,1.05,1.1,1.15,1.65,1.72,1.8,2.05,2.15,2.3):
        C=0
        for k in(1,2):
            e=np.exp(-2j*np.pi*k*t/p_);C+=abs((pr*e).sum())**2/(np.abs(w_)**2).sum()*0+abs((pr*e).sum())**2*2/n/E
        if C>best[0]:best=(C,p_)
    return best
for i,q in sorted(B,key=lambda t:(int(t[1].centroid.x//250),int(t[1].centroid.y//250))):
    if (int(q.centroid.x//250)+50)%n!=w or q.area<35:continue
    q=q if q.is_valid else q.buffer(0);g=max(q.geoms,key=lambda t:t.area) if hasattr(q,'geoms') else q
    c=np.array(g.exterior.coords);d=np.diff(c,axis=0);L=np.hypot(*d.T);k=L.argmax();an=math.atan2(d[k,1],d[k,0]);cx,cz=(q.bounds[0]+q.bounds[2])/2+.9,(q.bounds[1]+q.bounds[3])/2+.45
    r=c-[cx-.9,cz-.45];u=r[:,0]*math.cos(an)+r[:,1]*math.sin(an);v=-r[:,0]*math.sin(an)+r[:,1]*math.cos(an);W,H=int(2*(abs(u).max()+2)/P),int(2*(abs(v).max()+2)/P)
    if W*H>3e6:continue
    f=crop(cx,cz,an,W,H).astype(np.float32);l=f.mean(2);br=f[...,2]-f[...,0]
    F=np.zeros((H,W),np.uint8);cv2.fillPoly(F,[np.round(np.stack([u/P+W/2,v/P+H/2],1)).astype(np.int32)],1);F=cv2.dilate(F,np.ones((9,9),np.uint8))>0
    if l[F].max(initial=0)<60:continue
    md=np.percentile(l[F],70);hp=l-cv2.GaussianBlur(l,(0,0),7)
    M1=(l<min(125,md-22))&(l>18)&(cv2.GaussianBlur(br,(0,0),2)>-6)&F;M1=cv2.morphologyEx(M1.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));M1=cv2.morphologyEx(M1,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    sl=cv2.GaussianBlur(l,(0,0),5);lin=np.maximum(cv2.GaussianBlur((hp>3).astype(np.float32),(0,0),4),0);sd=cv2.GaussianBlur(hp*hp,(0,0),5)**.5
    M2=((sd>4)&(sd<26)&(sl<150)&(sl>35)&(cv2.GaussianBlur(br,(0,0),4)>-2)&F).astype(np.uint8);M2=cv2.morphologyEx(M2,cv2.MORPH_OPEN,np.ones((13,13),np.uint8))
    for ty,M in((0,M1),(1,M2)):
        nl,lb,st,_=cv2.connectedComponentsWithStats(M,connectivity=4)
        for k in range(1,nl):
            x,y,ww,hh,A=st[k]
            if A*P*P<(2.4 if ty==0 else 11) or min(ww,hh)*P<.8 or A<.72*ww*hh and ty==0 or A<.6*ww*hh:continue
            R_=l[y:y+hh,x:x+ww];pu,Pu=per(R_[1:-1].mean(0));pv,Pv=per(R_[:,1:-1].mean(1)) if hh*P>1.8 else (0,0);sc=max(pu,pv)
            if sc<.3:continue
            uu,vv=(x+ww/2-W/2)*P,(y+hh/2-H/2)*P;X_,Z_=cx+uu*math.cos(an)-vv*math.sin(an),cz+uu*math.sin(an)+vv*math.cos(an)
            a_=an;rc=Polygon([(X_+.9+p*math.cos(a_)-t*math.sin(a_),Z_+.45+p*math.sin(a_)+t*math.cos(a_)) for p,t in((-ww*P/2,-hh*P/2),(ww*P/2,-hh*P/2),(ww*P/2,hh*P/2),(-ww*P/2,hh*P/2))]);sh=PT.query(rc,predicate='intersects');lab=max([rc.intersection(PO[int(t)]).area for t in sh],default=0)/rc.area
            o=int(Pu<1.3) if pu>=pv else int(Pv>1.3);dk=l[max(0,y-6):y+hh+6,max(0,x-6):x+ww+6]
            out.append([i,round(X_,2),round(Z_,2),round(ww*P,2),round(hh*P,2),round(math.degrees(an),1),round(sc,2),round(float(R_.mean())),round(float(br[y:y+hh,x:x+ww].mean()),1),0 if o else 1,ty,round(A/ww/hh,2),round(float(np.percentile(dk,85)-R_.mean())),round(lab,2),[round(float(t),2) for t in(pu,Pu,pv,Pv,*f[y:y+hh,x:x+ww].reshape(-1,3).mean(0),R_.std(),md,np.abs(hp[y:y+hh,x:x+ww]).mean(),np.percentile(R_,10),np.percentile(R_,90),(hp[y:y+hh,x:x+ww]>4).mean(),q.area)]])
json.dump(out,open(S+f'sola/r{w}.json','w'));print(w,len(out))
