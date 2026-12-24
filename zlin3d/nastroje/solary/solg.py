# dorostení: podle barvy jistého panelu na domě najde všechny jeho řady -> sola/rsel.json; python3 solg.py w n
import sys
_a=sys.argv[:];src=open('/tmp/claude-0/s/296628641854/scratchpad/solr.py').read();exec(src[:src.index("for i,q in sorted(B")])
A=[e for v in range(3) for e in json.load(open(S+f'sola/r{v}.json'))];p=np.load(S+'sola/rp.npy');LB={int(k):v for k,v in json.load(open(S+'sola/rlab.json')).items()};BB=dict(B);by={}
for k,e in enumerate(A):
    if LB.get(e[0])==1 and e[13]<.3:by.setdefault(e[0],[]).append(k)
out=[];ks_=sorted(by)[w::n]
for i in ks_:
    ks=sorted(by[i],key=lambda k:-p[k]);s=A[ks[0]];q=BB[i];q=q if q.is_valid else q.buffer(0);an=math.radians(s[5]);c_,s_=math.cos(an),math.sin(an)
    b=q.bounds;cx,cz=(b[0]+b[2])/2+1,(b[1]+b[3])/2+.5;R=math.hypot(b[2]-b[0],b[3]-b[1])/2+4
    W=H=int(2*R/P)
    if W>1400:out+=[A[k][:10] for k in ks if p[k]>.3];continue
    im=crop(cx,cz,an,W,H);lab=cv2.cvtColor(cv2.medianBlur(im,3),cv2.COLOR_RGB2LAB).astype(float)
    def loc(x,z):x,z=x-cx,z-cz;return (x*c_+z*s_)/P+W/2,(-x*s_+z*c_)/P+H/2
    fm=np.zeros((H,W),np.uint8)
    for g in(q.geoms if hasattr(q,'geoms') else [q]):
        for dx,dz in((0,0),(.8,.4),(1.6,.8),(2.6,1.3)):cv2.fillPoly(fm,[np.array([loc(x+dx,z+dz) for x,z in g.exterior.coords]).round().astype(np.int32)],1)
    seeds=[A[k] for k in ks if p[k]>max(.3,.7*p[ks[0]])][:4] or [s];mk=np.zeros((H,W),bool);ref=[]
    for e in seeds:
        if abs((e[5]-s[5]+45)%90-45)>4:continue
        u,v=loc(e[1],e[2]);a,b_=(e[3],e[4]) if abs(math.cos(math.radians(e[5]-s[5])))>.7 else (e[4],e[3]);a/=2*P;b_/=2*P
        y0,y1,x0,x1=[int(round(t)) for t in(v-b_+1,v+b_-1,u-a+1,u+a-1)];T_=lab[max(0,y0):y1,max(0,x0):x1].reshape(-1,3)
        if len(T_)<20:continue
        r=np.median(T_[T_[:,0]<=np.percentile(T_[:,0],65)],0)
        if ref and np.abs(r-ref[0]).sum()>30:continue
        ref.append(r)
    if not ref:continue
    D_=np.min([np.sqrt(((lab[:,:,0]-r[0])*.75)**2+((lab[:,:,1]-r[1])*1.6)**2+((lab[:,:,2]-r[2])*1.6)**2) for r in ref],0)
    ro=np.median(lab[(fm>0)&(D_>18)],0) if ((fm>0)&(D_>18)).sum()>200 else np.array([190,128,132.]);sep=float(np.sqrt(((ro-ref[0])*np.array([.75,1.6,1.6])**1**1).dot(ro-ref[0]))) if 0 else math.sqrt(((ro[0]-ref[0][0])*.75)**2+((ro[1]-ref[0][1])*1.6)**2+((ro[2]-ref[0][2])*1.6)**2)
    if sep<16:out+=[A[k][:10] for k in ks if p[k]>.3][:3];continue
    m=((D_<min(20,.45*sep))&(fm>0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    lb,nn=nd.label(m);sl=nd.find_objects(lb);L=[]
    for t in range(nn):
        Y,X=sl[t];mm=lb[sl[t]]==t+1;m2=nd.binary_fill_holes(mm)
        for rep in range(5):
            if m2.sum()<75:break
            k_=nd.uniform_filter(m2.astype(float),(3,3))>.6;bst=maxrect(k_)
            if bst[0]<90:break
            ar,xx,yy,ww,hh=bst;m2[max(0,yy-1):yy+hh+1,max(0,xx-1):xx+ww+1]=False
            if min(ww,hh)<6 or ar*P*P<1.5 or min(ww,hh)*P>9 and 0:continue
            u=(X.start+xx+ww/2-W/2)*P;v=(Y.start+yy+hh/2-H/2)*P;x=cx+u*c_-v*s_;z=cz+u*s_+v*c_;L.append([i,float(x),float(z),ww*P,hh*P,s[5],float(p[ks[0]]),0,0,1 if min(ww,hh)*P>1.5 and hh<ww else 0])
    out+=L
json.dump(out,open(S+f'sola/g{w}.json','w'));print(w,len(ks_),len(out),round(sum(e[3]*e[4] for e in out)))
