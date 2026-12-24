# solární panely na střechách z ortofota 0,125 m: pravidelná mřížka rámečků (1 × 1,7 m) v osách budovy; python3 solb.py w n -> sola/g{w}.json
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

P=.125;out=[];BIG=set(json.load(open(S+'sola/big.json')))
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
for i,q in sorted(B,key=lambda t:(int(t[1].centroid.x//250),int(t[1].centroid.y//250))):
    if i not in BIG or i%n!=w:continue
    q=q if q.is_valid else q.buffer(0);g=max(q.geoms,key=lambda t:t.area) if hasattr(q,'geoms') else q
    c=np.array(g.exterior.coords);d=np.diff(c,axis=0);L=np.hypot(*d.T);k=L.argmax();an=math.atan2(d[k,1],d[k,0]);cx,cz=(q.bounds[0]+q.bounds[2])/2+.9,(q.bounds[1]+q.bounds[3])/2+.45
    r=c-[cx-.9,cz-.45];u=r[:,0]*math.cos(an)+r[:,1]*math.sin(an);v=-r[:,0]*math.sin(an)+r[:,1]*math.cos(an);W,H=int(2*(abs(u).max()+2)/P),int(2*(abs(v).max()+2)/P)
    if W*H>9e6:continue
    f=crop(cx,cz,an,W,H).astype(np.float32);l=f.mean(2);br=f[...,2]-f[...,0]
    F=np.zeros((H,W),np.uint8);cv2.fillPoly(F,[np.round(np.stack([u/P+W/2,v/P+H/2],1)).astype(np.int32)],1);F=cv2.dilate(F,np.ones((9,9),np.uint8))
    hp=l-cv2.GaussianBlur(l,(0,0),9);hp=np.clip(hp,-30,30);X,Y=np.meshgrid(np.arange(W)*P,np.arange(H)*P)
    def en(ax,PS):
        o=np.zeros((H,W),np.float32);C=X if ax==0 else Y;sg=(9,4) if ax==0 else (4,9)
        for p_ in PS:
            a_,b_=(hp*np.cos(2*np.pi*C/p_)).astype(np.float32),(hp*np.sin(2*np.pi*C/p_)).astype(np.float32);e=np.hypot(cv2.GaussianBlur(a_,(0,0),sigmaX=sg[0],sigmaY=sg[1]),cv2.GaussianBlur(b_,(0,0),sigmaX=sg[0],sigmaY=sg[1]))*2;o=np.maximum(o,e)
        return o
    s1,s2=(1.0,1.07,1.14),(1.6,1.7,1.8);ex,ey,Ex,Ey=en(0,s1),en(1,s1),en(0,s2),en(1,s2)
    sl=cv2.GaussianBlur(l,(0,0),3);sb=cv2.GaussianBlur(br,(0,0),4);sA,sB=ex+.6*Ey,ey+.6*Ex;s=np.maximum(sA,sB)/np.clip(sl/60,.5,1.6)
    m=((s>3.2)&(sl<125)&(sl>22)&(sb>1)&(F>0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));m=m[::2,::2].astype(bool)
    for it in range(40):
        a_=maxrect(m) if m.any() else (0,)
        if a_[0]*P*P*4<2.4:break
        _,x,y,ww,hh=a_;m[y:y+hh,x:x+ww]=False
        if min(ww,hh)*.25<.85:continue
        uu,vv=((x+ww/2)*2-W/2)*P,((y+hh/2)*2-H/2)*P;sl_=(slice(y*2,(y+hh)*2),slice(x*2,(x+ww)*2))
        out.append([i,round(cx+uu*math.cos(an)-vv*math.sin(an),2),round(cz+uu*math.sin(an)+vv*math.cos(an),2),round(ww*.25,2),round(hh*.25,2),round(math.degrees(an),1),round(float(s[sl_].mean()),1),round(float(sl[sl_].mean())),round(float(sb[sl_].mean()),1),int(sB[sl_].mean()>sA[sl_].mean())])
json.dump(out,open(S+f'sola/g{w}.json','w'));print(w,len(out))
