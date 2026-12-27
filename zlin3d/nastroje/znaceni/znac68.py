# vodorovné značení z ortofota 0,125 m: python3 -I znac.py a_b [a_b …] -> znac68/{a}_{b}.json  (obdélníky a mnohoúhelníky v metrech)
import sys,json,math,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import cv2
S='/tmp/claude-0/s/296628641854/scratchpad/';R=json.load(open(S+'cesty68.json'));PAD=12;K=8
CL={'primary','secondary','tertiary','residential','unclassified','motorway','service'}
SEG=[]
for ri,r in enumerate(R):
    if r[0] in CL and r[1]>=3:
        l=r[3]
        for i in range(0,len(l)-3,2):SEG.append((l[i],l[i+1],l[i+2],l[i+3],r[1],ri))
AVP=[np.array(q[1],float).reshape(-1,2) for q in json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av']];SA=np.array([s[:4] for s in SEG]);BD={}
def _b(r):
    p=np.array(r,float).reshape(-1,2);x0,z0=p.min(0);x1,z1=p.max(0)
    for i in range(int((x0-PAD)//250),int((x1+PAD)//250)+1):
        for j in range(int((z0-PAD)//250),int((z1+PAD)//250)+1):BD.setdefault((i,j),[]).append(p)
Z_='/home/user/Claud/zlin3d/'
for q in json.load(open(Z_+'zlin.json'))['b']:
    if q[1]<2 and q[1]!=99:_b(q[4][0])
for f_ in('zlin_domy.json','zlin_zapad.json'):
    for q in json.load(open(Z_+f_))['n']:_b([v/10 for v in q[0]])
PV=[]
for f_,px in(('zlin_povrch.png',-3500),('zlin_zapad_povrch.png',-7250)):
    q=Image.open('/home/user/Claud/zlin3d/'+f_);g=np.array(q.convert('RGB'))==np.array([0x72,0x70,0x6b]);PV.append((px,g.all(2)|(np.array(q)==11)))
def zpev(X0,Z0,n):
    m=n//(2*K)+3;ix=int(math.floor(X0/2));iz=int(math.floor(Z0/2));o=np.zeros((m,m),np.uint8)
    for px,g in PV:
        a=ix-px//2;b=iz+3400
        ys=np.arange(b,b+m);xs=np.arange(a,a+m);ok=np.ix_((ys>=0)&(ys<g.shape[0]),(xs>=0)&(xs<g.shape[1]));o[ok]|=g[np.ix_(ys[(ys>=0)&(ys<g.shape[0])],xs[(xs>=0)&(xs<g.shape[1])])]
    o=cv2.dilate(o,np.ones((3,3),np.uint8));b=np.kron(o,np.ones((2*K,2*K),np.uint8));dx=int(round((X0-ix*2)*K));dz=int(round((Z0-iz*2)*K));return b[dz:dz+n,dx:dx+n]
C={}
def tile(i,j):
    if (i,j) not in C:
        f=S+f'hi/{i}_{j}.jpg'
        try:C[i,j]=np.array(Image.open(f).convert('RGB').resize((2000,2000)))
        except Exception:C[i,j]=None
        if len(C)>12:C.pop(next(iter(C)))
    return C.get((i,j))
def patch(a,b):
    n=2000+2*PAD*K;o=np.zeros((n,n,3),np.uint8);p=PAD*K
    for di in(-1,0,1):
        for dj in(-1,0,1):
            t=tile(a+di,b+dj)
            if t is None:continue
            x=p+di*2000;y=p+dj*2000;X0,X1=max(0,x),min(n,x+2000);Y0,Y1=max(0,y),min(n,y+2000)
            if X1>X0 and Y1>Y0:o[Y0:Y1,X0:X1]=t[Y0-y:Y1-y,X0-x:X1-x]
    return o
DISC=lambda r:(np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.2).astype(np.uint8)
def run(a,b,dbg=None):
    X0,Z0=a*250-PAD,b*250-PAD;im=patch(a,b);n=im.shape[0]
    f=(np.maximum(SA[:,0],SA[:,2])>X0-10)&(np.minimum(SA[:,0],SA[:,2])<X0+n/K+10)&(np.maximum(SA[:,1],SA[:,3])>Z0-10)&(np.minimum(SA[:,1],SA[:,3])<Z0+n/K+10)
    M=np.zeros((n,n),np.uint8)
    for k in np.where(f)[0]:
        x,z,x2,z2,w,_=SEG[k];cv2.line(M,(int((x-X0)*K),int((z-Z0)*K)),(int((x2-X0)*K),int((z2-Z0)*K)),1,int((w+(12 if w>=7 else 3))*K))
    N=np.zeros((n,n),np.uint8)
    for k in np.where(f)[0]:
        x,z,x2,z2,w,_=SEG[k];cv2.line(N,(int((x-X0)*K),int((z-Z0)*K)),(int((x2-X0)*K),int((z2-Z0)*K)),1,int((w+.4)*K))
    M|=N
    for p in AVP:
        if p[:,0].max()>X0 and p[:,0].min()<X0+n/K and p[:,1].max()>Z0 and p[:,1].min()<Z0+n/K:cv2.fillPoly(M,[np.round((p-[X0,Z0])*K).astype(np.int32)],1);cv2.polylines(M,[np.round((p-[X0,Z0])*K).astype(np.int32)],True,1,6)
    for p in BD.get((a,b),[]):cv2.fillPoly(M,[np.round((p-[X0,Z0])*K).astype(np.int32)],0)
    if not M.any():return []
    A=im.astype(np.float32);A=cv2.GaussianBlur(A,(0,0),.6);l=A.min(2);mx=A.max(2);op=cv2.morphologyEx(l,cv2.MORPH_OPEN,DISC(5));t=l-op
    neu=((mx-l)<.21*mx+6)|((op<80)&(A[...,2]>=A[...,1]-3)&(A[...,1]>=A[...,0]-5)&((mx-l)<.6*mx+4))
    # asfalt: šedý, ne moc světlý, hladký
    gr=(A[...,1]>A[...,0]*1.03)&(A[...,1]>A[...,2]*1.06);opm=cv2.blur(op,(49,49));mm=(M>0)
    low=(t>np.where(op<60,np.maximum(5,.12*op),np.maximum(9,.085*op)))&neu&mm&~gr;hi=(t>np.where(op<60,np.maximum(8,.2*op),np.maximum(17,.17*op)))&low
    # rozdělit slité pruhy: práh na 45 % místního maxima
    low&=t>.45*cv2.dilate(t*low,DISC(5));hi&=low
    lab,k=nd.label(low,np.ones((3,3)))
    if not k:return []
    keep=np.unique(lab[hi]);ob=nd.find_objects(lab);pd=cv2.dilate(np.isin(lab,keep[keep>0]).astype(np.uint8),DISC(2))>0
    inn=lambda x,z:a*250<=x<a*250+250 and b*250<=z<b*250+250
    def side(x,z,x2,z2):                     # rozdíl jasu po obou stranách, zda je po stranách asfalt; 1 = obě strany stejné a hladké
        L=math.hypot(x2-x,z2-z);
        if L<.05:return 0
        ux,uz=(x2-x)/L,(z2-z)/L;m=max(3,int(L/.25));q=(np.arange(m)+.5)/m*L;v=[]
        for d in(-1,1):
            for o in(.55,.8):
                X=((x+ux*q-uz*o*d-X0)*K).astype(int).clip(0,n-1);Y=((z+uz*q+ux*o*d-Z0)*K).astype(int).clip(0,n-1);w=~pd[Y,X]
                v.append((np.median(l[Y,X][w]) if w.sum()>1 else np.nan,gr[Y,X].mean()))
        A1=np.nanmean([v[0][0],v[1][0]]) if not(np.isnan(v[0][0]) and np.isnan(v[1][0])) else np.nan;B1=np.nanmean([v[2][0],v[3][0]]) if not(np.isnan(v[2][0]) and np.isnan(v[3][0])) else np.nan
        if max(q[1] for q in v)>.35:return 0
        if np.isnan(A1) and np.isnan(B1):return .5
        if np.isnan(A1) or np.isnan(B1):return .7
        return round(float(min(A1,B1)/max(A1,B1)),2)
    out=[]
    for q in keep:
        if q==0:continue
        s=ob[q-1];y0,y1,x0,x1=s[0].start,s[0].stop,s[1].start,s[1].stop
        c=lab[s]==q;ar=int(c.sum())
        if ar<6:continue
        g=8;Y0,Y1,XX0,XX1=max(0,y0-g),min(n,y1+g),max(0,x0-g),min(n,x1+g);cc=np.zeros((Y1-Y0,XX1-XX0),np.uint8);cc[y0-Y0:y1-Y0,x0-XX0:x1-XX0]=c
        ring=(cv2.dilate(cc,DISC(5))>0)&(cv2.dilate(cc,DISC(2))==0)&~pd[Y0:Y1,XX0:XX1]
        if ring.sum()<8:continue
        L=l[Y0:Y1,XX0:XX1][ring];med=np.median(L);G=gr[Y0:Y1,XX0:XX1][ring].mean();bad=(np.abs(L-med)>.2*med+6).mean();cont=np.median(l[s][c])/max(med,1)
        if med<16 or med>195 or G>.15 or cont<1.08:continue
        pts=np.argwhere(c)[:,::-1].astype(np.float32);(ux,uy),(w,h),an=cv2.minAreaRect(pts);w+=1;h+=1
        if w<h:w,h=h,w;an+=90
        fill=ar/(w*h);W=(x0+ux+.5)/K+X0,(y0+uy+.5)/K+Z0;A0=math.radians(an)%math.pi
        if w/K<.4:continue
        hu=np.zeros(cc.shape,np.uint8);cv2.fillConvexPoly(hu,cv2.convexHull((pts+[x0-XX0,y0-Y0]).astype(np.int32)),1);IN=(hu>0)&(cv2.dilate(cc,DISC(2))==0)
        car=IN.sum()>25 and w/K<9 and (np.abs(l[Y0:Y1,XX0:XX1][IN]-med)>.22*med+6).mean()>.3
        if car or bad>.45:continue
        e=dict(c=[round(W[0],2),round(W[1],2)],l=round(w/K,2),w=round(h/K,2),a=round(A0,4),f=round(fill,2),k=round(float(cont),2),b=round(float(bad),2))
        if 2.6<w/K<7.6 and .35<h/K<2.6 and inn(*W):
            m=sipka(pts,(x0,y0),W,A0,X0,Z0)
            if 1:
                e['s']=m or ['?',0];cn=max(cv2.findContours(cv2.copyMakeBorder(c.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)
                e['q']=[round(float(v),2) for x,y in cv2.approxPolyDP(cn,.8,True)[:,0]-1 for v in((x0+x+.5)/K+X0,(y0+y+.5)/K+Z0)]
        if fill>.6 and h/K<1.05 and w/K<16:
            if e.get('s',['?'])[0]=='?' and fill>.72:e.pop('s',0);e.pop('q',0)
            if inn(*W):
                u,v=math.cos(A0)*w/K/2,math.sin(A0)*w/K/2;e['t']='r';e['h']=side(W[0]-u,W[1]-v,W[0]+u,W[1]+v);out.append(e)
        else:
            if 's' in e:e['t']='a';out.append(e)
            if w/K<=2 or 's' in e and fill>.5:continue
            P=lines(c,x0,y0,X0,Z0);T=sum(math.hypot(p[2]-p[0],p[3]-p[1]) for p in P);hh=[side(*p[:4]) for p in P]
            for p,h1 in zip(P,hh):
                if inn((p[0]+p[2])/2,(p[1]+p[3])/2):out.append(dict(t='s',p=p,h=h1,k=e['k'],T=round(T,1),q=int(q)))
    if dbg:
        d=Image.fromarray((im*.75).astype(np.uint8));D=ImageDraw.Draw(d)
        for r in out:
            if r['t'] in 'ra':P=[rect(r)]
            else:q=r['p'];P=[rect(dict(c=[(q[0]+q[2])/2,(q[1]+q[3])/2],l=math.hypot(q[2]-q[0],q[3]-q[1]),w=q[4],a=math.atan2(q[3]-q[1],q[2]-q[0])))]
            for p in P:D.polygon([((p[i]-X0)*K,(p[i+1]-Z0)*K) for i in range(0,len(p),2)],outline={'r':(255,60,60),'a':(80,255,80),'s':(90,160,255)}[r['t']])
            if 's' in r and r['s'][1]>.7:D.text(((r['c'][0]-X0)*K+8,(r['c'][1]-Z0)*K),r['s'][0]+' %.2f'%r['s'][1],fill=(255,255,0))
        d.save(dbg)
    return out
# šablony šipek V 9a (délka 5 m, hrot dole v +x): každá = seznam mnohoúhelníků (x podél směru jízdy, y vpravo)
def tpl(kind):
    P=[]
    st=lambda x0,x1:P.append([(x0,-.09),(x1,-.09),(x1,.09),(x0,.09)])
    if kind=='-':st(-2.5,2.5);return P
    if 'S' in kind:st(-2.5,1.);P.append([(1.,-.36),(2.5,0),(1.,.36)])
    else:st(-2.5,.6)
    for ch,d in(('R',1),('L',-1)):
        if ch in kind:P.append([(-.35,0),(-.05,0),(.95,.62*d),(.75,.75*d)]);P.append([(1.35,.28*d),(.35,1.05*d),(1.9,1.25*d)])
    return P
TP={}
for k_ in('-','S','L','R','SL','SR','LR'):
    m=np.zeros((48,72),np.uint8)
    for p in tpl(k_):cv2.fillPoly(m,[np.round(np.array([(x*10+36,y*10+24) for x,y in p])).astype(np.int32)],1)
    TP[k_]=cv2.GaussianBlur(cv2.dilate(m,np.ones((2,2),np.uint8)).astype(np.float32),(0,0),.9)
def sipka(pts,o,W,A0,X0,Z0):
    ln=0;x=(pts[:,0]+o[0]+.5)/K+X0-W[0];z=(pts[:,1]+o[1]+.5)/K+Z0-W[1];best=None
    for s in(0,math.pi):
        for da in(-.1,0,.1):
            a=A0+s+da;u=x*math.cos(a)+z*math.sin(a);v=-x*math.sin(a)+z*math.cos(a);L=u.max()-u.min();sc=5/L if 3<L<7 else 1
            m=np.zeros((48,72),np.float32);U=((u-(u.max()+u.min())/2)*10*sc+36);V=v*10*sc**.5+24
            for du in(-.6,0,.6):
                for dv in(-.6,0,.6):
                    ii=np.round(V+dv).astype(int);jj=np.round(U+du).astype(int);q=(ii>=0)&(ii<48)&(jj>=0)&(jj<72);m[ii[q],jj[q]]=1
            m=cv2.GaussianBlur(cv2.erode(cv2.dilate(m,np.ones((3,3),np.uint8)),np.ones((2,2),np.uint8)),(0,0),.9);F=np.fft.rfft2(m)
            for k_,T in TP.items():
                cc=np.fft.irfft2(F*np.conj(np.fft.rfft2(T)),s=(48,72));q=cc.max()/math.sqrt((m*m).sum()*(T*T).sum())
                if k_=='-':ln=max(ln,q);continue
                if best is None or q>best[0]:
                    i,j=np.unravel_index(cc.argmax(),cc.shape);i=i-48 if i>24 else i;j=j-72 if j>36 else j;cu=(u.max()+u.min())/2+j/10/sc;cv=i/10/sc**.5
                    best=(q,k_,a,W[0]+cu*math.cos(a)-cv*math.sin(a),W[1]+cu*math.sin(a)+cv*math.cos(a),5/sc)
    return [best[1],round(float(best[0]),2),round(best[2],3),round(float(best[3]),2),round(float(best[4]),2),round(best[5],2)] if best and best[0]>.7 and best[0]>ln+.03 else None
def rect(r):
    u,v=math.cos(r['a']),math.sin(r['a']);x,z=r['c'];h,w=r['l']/2,r['w']/2
    return [x+u*h-v*w,z+v*h+u*w,x-u*h-v*w,z-v*h+u*w,x-u*h+v*w,z-v*h-u*w,x+u*h+v*w,z+v*h-u*w]
def lines(c,x0,y0,X0,Z0):
    # dlouhé a zakřivené čáry: řez po ~2 m podél hlavního směru složky (kostra by dělala chloupky)
    from skimage.morphology import skeletonize
    sk=skeletonize(c);D=nd.distance_transform_edt(np.pad(c,1))[1:-1,1:-1];P=set(map(tuple,np.argwhere(sk)));o=[]
    nb=lambda p:[(p[0]+i,p[1]+j) for i in(-1,0,1) for j in(-1,0,1) if (i or j) and (p[0]+i,p[1]+j) in P]
    dg={p:len(nb(p)) for p in P};used=set();st=[p for p in P if dg[p]!=2] or list(P)[:1]
    for s in st:
        for q in nb(s):
            if (s,q) in used:continue
            ch=[s,q];used|={(s,q),(q,s)}
            while dg[ch[-1]]==2:
                nx=[t for t in nb(ch[-1]) if t!=ch[-2] and (ch[-1],t) not in used]
                if not nx:break
                used|={(ch[-1],nx[0]),(nx[0],ch[-1])};ch.append(nx[0])
            if len(ch)<7:continue
            w=2*np.median([D[t] for t in ch])/K-.03;ap=cv2.approxPolyDP(np.array(ch)[:,::-1].reshape(-1,1,2).astype(np.int32),1.3,False)[:,0]
            for p,q2 in zip(ap,ap[1:]):o.append([round((x0+p[0]+.5)/K+X0,2),round((y0+p[1]+.5)/K+Z0,2),round((x0+q2[0]+.5)/K+X0,2),round((y0+q2[1]+.5)/K+Z0,2),round(float(w),2)])
    return o
if __name__=='__main__':
    os.makedirs(S+'znac65',exist_ok=True)
    for t in sys.argv[1:]:
        a,b=map(int,t.split('_'));o=run(a,b,S+f'znac68/{t}.png' if os.environ.get('DBG') else None);json.dump(o,open(S+f'znac68/{t}.json','w'),default=float);print(t,len(o),{k:sum(r['t']==k for r in o) for k in 'ras'},flush=True)
