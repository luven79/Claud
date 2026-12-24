"""Stavby, které v mapovém podkladu chybí, a budovy s různě vysokými částmi – z laseru a ortofota ČÚZK.
Použití: python3 build_domy.py deleni | obrysy | strechy | barvy | zapis   (v tomto pořadí, aktuální složka;
předtím build_vysky.py stahni+mozaika, build_strechy.py stahni, build_stromy.py ortofoto a build_povrch.py)
deleni  = budovy s více výškami -> split.json (konstanta VYS v index.html; bl.json = {id:[styl,výška,terén,podlaží]} vypsaný z modelu)
obrysy  = nalezené stavby -> domy2.json, domy2D.json;  strechy = tvar a výška střech -> str2.json;  barvy -> roofc2.npy
zapis   = zlin_domy.json (bez míst hotových ručně podle fotek a bez zaparkovaných autobusů a kamionů)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));KROK=sys.argv[1]
if KROK in('deleni','zapis'):
    # rozdělení budov s více výškami: opakované řezy rovnoběžné se stěnami, dokud nejsou části rovné
    import json,re,numpy as np
    from shapely.geometry import Polygon
    from shapely import contains_xy
    D=json.load(open(HERE+'/zlin.json'));bl=json.load(open('bl.json'));J=open(HERE+'/index.html').read();T=np.load(HERE+'/strechy.npy')
    VOLNE={1137,1304,1401,2504,2795,2798,2931,2954,3250,1398,1520,2594,2825,2834,2932,8087,8109}
    SH=[(float(a),float(b),int(c)) for a,b,c in re.findall(r'\[(-?[\d.]+),(-?[\d.]+),"[^"]*","\w",(\d+)\]',J)]
    from shapely.geometry import Point
    S=np.zeros((10000,7500),'f4')
    for j in range(8):
        for i in range(6):S[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100
    OK={'house','panelak','panel','obec','bata','plain','brick','hbrick','shed'}
    def pts(g):
        e=g.buffer(-1.2)
        if e.is_empty:return None
        x0,z0,x1,z1=map(int,np.floor(g.bounds));X,Z=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(z0,z1+1)+.5);m=contains_xy(e,X,Z)
        if m.sum()<20:return None
        X,Z=X[m],Z[m];xi,zi=(X+3500).astype(int),(Z+6800).astype(int)
        if xi.min()<0 or zi.min()<0 or xi.max()>7499 or zi.max()>9999:return None
        return X,Z,S[zi,xi]
    mad=lambda v:float(np.abs(v-np.median(v)).mean())
    def cut(g,u,dep):
        p=pts(g)
        if p is None:return None
        X,Z,v=p;b=mad(v)
        if b<.75 or dep==0:return [(g,float(np.median(v)),b,len(v))]
        best=None;n=len(v)
        for d in(u,np.array([-u[1],u[0]])):
            t=X*d[0]+Z*d[1];o=np.argsort(t);t=t[o];s=v[o]
            for c in range(max(20,int(n*.08)),min(n-20,int(n*.92)),max(1,n//70)):
                a,q=s[:c],s[c:]
                if abs(np.median(a)-np.median(q))<1.8:continue
                k=(mad(a)*c+mad(q)*(n-c))/n
                if best is None or k<best[0]:best=(k,d,(t[c-1]+t[c])/2)
        if best is None or best[0]>.8*b:return [(g,float(np.median(v)),b,n)]
        d=best[1];q=d*best[2];nn=np.array([-d[1],d[0]]);L=600;R=[]
        for sg in(-1,1):
            h=g.intersection(Polygon([q-nn*L,q+nn*L,q+nn*L+sg*d*L,q-nn*L+sg*d*L]));gs=[x for x in getattr(h,'geoms',[h]) if x.geom_type=='Polygon' and x.area>6]
            for x in gs:
                if x.interiors or x.area<45:return [(g,float(np.median(v)),b,n)]
                r=cut(x,u,dep-1)
                if r is None:return [(g,float(np.median(v)),b,n)]
                R+=r
        return R
if KROK=='deleni':
    out=[];sk={}
    for q,b in enumerate(D['b']):
        if T[q,1]>>4==7 or b[4][0][1]<-4600 or len(b[4])>1:continue
        r=np.array(b[4][0]).reshape(-1,2);P=Polygon(r)
        if P.area<220 or not P.is_valid:continue
        if bl.get(str(q),['?'])[0] not in OK:continue
        p=pts(P)
        if p is None or mad(p[2])<1.3:continue
        e=np.roll(r,-1,0)-r;L=np.hypot(e[:,0],e[:,1]);u=e[L.argmax()]/L.max();R=cut(P,u,3);b0=mad(p[2])
        if len(R)<2 or len(R)>6:continue
        k=sum(x[2]*x[3] for x in R)/sum(x[3] for x in R);g0=min(x[1] for x in R)
        if k>.5*b0 or k>1.1 or max(x[2] for x in R)>2.5:sk[q]=(len(R),round(b0,1),round(k,2));continue
        if len(re.findall(r'(?<![\d.\-#\w])%d(?![\d.\w])'%q,J)) and q not in VOLNE:sk[q]='kod';continue
        R.sort(key=lambda x:-x[0].area);h=[Point(a,c) for a,c,i in SH if i==q]
        if h:R.sort(key=lambda x:sum(x[0].distance(p) for p in h))
        out.append([q]+[[round(x[1],1),np.round(np.array(x[0].simplify(.05).exterior.coords)[:-1],1).ravel().tolist()] for x in R])
    json.dump(out,open('split.json','w'),separators=(',',':'))
    print(len(out),len(open('split.json').read()),'kod',[q for q,v in sk.items() if v=='kod']);print('nejde',{q:v for q,v in sk.items() if v!='kod'});print([(r[0],[x[0] for x in r[1:]]) for r in out])
if KROK=='obrysy':
    # chybějící stavby z laseru a ortofota -> domy2.json: [[obrys v metrech], druh]
    import json,numpy as np
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    from shapely.geometry import box,Polygon
    from shapely.ops import unary_union
    D=json.load(open(HERE+'/zlin.json'));T=np.load(HERE+'/strechy.npy');px=lambda r:[(r[k]+3500-.5,r[k+1]+6800-.5) for k in range(0,len(r),2)]
    M=Image.new('L',(7500,10000));d=ImageDraw.Draw(M)
    for q,b in enumerate(D['b']):
        if T[q,1]>>4!=7:d.polygon(px(b[4][0]),fill=1)
    M0=np.asarray(M).astype(bool);M=nd.binary_dilation(M0,iterations=2);M4=nd.binary_dilation(M0,iterations=4)
    BR=Image.new('L',(7500,10000));d=ImageDraw.Draw(BR);RP=[];RA=[]
    for r in D['r']:
        l=r[3];w=int((r[1]or 4));d.line(px(l),fill=1,width=w+(6 if r[0]in('primary','secondary','tertiary','rail','trunk','motorway') else 0))
        if r[0]in('footway','path','track','steps'):continue
        for k in range(0,len(l)-3,2):
            a,b=np.array(l[k:k+2]),np.array(l[k+2:k+4]);L=np.hypot(*(b-a))
            for t in np.arange(.5,max(1,L),12):RP.append(a+(b-a)*min(1,t/max(L,.1)));RA.append(np.arctan2(b[1]-a[1],b[0]-a[0])%(np.pi/2))
    BR=np.asarray(BR)>0;KR=cKDTree(RP);RA=np.array(RA)
    BP=[];BA=[]
    for q,b in enumerate(D['b']):
        r=np.array(b[4][0]).reshape(-1,2);e=np.roll(r,-1,0)-r;k=np.hypot(e[:,0],e[:,1]).argmax();BP.append(r.mean(0));BA.append(np.arctan2(e[k][1],e[k][0])%(np.pi/2))
    KB=cKDTree(BP);BA=np.array(BA)
    LES=np.asarray(Image.open(HERE+'/zlin_lesy.png'))>0;PV=np.asarray(Image.open(HERE+'/zlin_povrch.png'))
    G=(np.load('dmr2.npy')-224.4413).astype('f4');out=[];sk={}
    def no(k):sk[k]=sk.get(k,0)+1
    S=np.zeros((10000,7500),'f4');O=np.zeros((10000,7500,3),'f4')
    for j in range(8):
        for i in range(6):
            s=np.s_[j*1250:(j+1)*1250,i*1250:(i+1)*1250];S[s]=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100;O[s]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((1250,1250),Image.BOX))
    g=np.repeat(np.repeat(G,2,0),2,1);H=S-nd.uniform_filter(g,3);gr=nd.uniform_filter(2*O[...,1]-O[...,0]-O[...,2],5)
    lap=np.abs(S-(np.roll(S,1,0)+np.roll(S,-1,0))/2)+np.abs(S-(np.roll(S,1,1)+np.roll(S,-1,1))/2);ro=nd.median_filter(lap,5)
    sd=(H>2.1)&(H<40)&((ro<.3)|(ro<.75)&(nd.median_filter(O[...,0]-O[...,2],3)>26))&~M&~BR&(gr<14);sd=nd.binary_opening(sd,iterations=1);l,n=nd.label(sd);z=np.bincount(l.ravel());sd&=(z>=12)[l]   # jádra střech
    g3=2*O[...,1]-O[...,0]-O[...,2];ok=(H>1.9)&(H<42)&~M&~BR&(nd.median_filter(g3,3)<16);m=nd.binary_dilation(sd,iterations=4,mask=ok)          # dorůst k okraji střechy
    m=nd.binary_opening(m,np.ones((3,3)));m=nd.binary_closing(m,iterations=1)&(H>1.5)&~M
    l,n=nd.label(m)
    def prav(V,mn=2.3):      # pravoúhlý obrys: hrany kratší než mn zmizí, sousední rovnoběžné se srovnají na delší z nich
        V=[list(map(float,v)) for v in V]
        for _ in range(400):
            n=len(V)
            if n<4:return None
            L=[abs(V[(k+1)%n][0]-V[k][0])+abs(V[(k+1)%n][1]-V[k][1]) for k in range(n)];k=min(range(n),key=lambda t:L[t])
            if n==4:break
            if L[k]>=mn:break
            a,b,c,d=(k-1)%n,k,(k+1)%n,(k+2)%n;ax=0 if abs(V[c][0]-V[b][0])>=abs(V[c][1]-V[b][1]) else 1   # krátká hrana b–c je podél osy ax
            if L[a]>=L[c]:v=V[b][ax];V[c][ax]=v;V[d][ax]=v
            else:v=V[c][ax];V[b][ax]=v;V[a][ax]=v
            W=[]
            for q in V:
                if not W or abs(q[0]-W[-1][0])+abs(q[1]-W[-1][1])>.01:W.append(q)
            while len(W)>1 and abs(W[0][0]-W[-1][0])+abs(W[0][1]-W[-1][1])<.01:W.pop()
            # body na přímce pryč
            X=[]
            for t in range(len(W)):
                p0,p1,p2=W[t-1],W[t],W[(t+1)%len(W)]
                if abs((p1[0]-p0[0])*(p2[1]-p1[1])-(p1[1]-p0[1])*(p2[0]-p1[0]))>.01:X.append(p1)
            V=X
        return Polygon(V)
    rot=lambda a:np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])   # řádkové vektory @ rot = souřadnice v ose
    # spojené stavby (řadové domy, haly s krčkem): členité kusy rozdělit v úzkých místech
    def obd(p):
        zz,xx=np.nonzero(p);P=np.stack([xx,zz],1)
        if len(P)>4000:P=P[::len(P)//4000]
        b=1e9
        for a in np.radians(np.arange(0,90,3)):
            q=P@rot(a);b=min(b,float(np.prod(np.quantile(q,.985,0)-np.quantile(q,.015,0)+1)))
        return p.sum()/b
    nn=n;ob=nd.find_objects(l);ns=0;fr=[(k,s) for k,s in enumerate(ob,1)]
    while fr:
        k,s=fr.pop();p=l[s]==k
        if p.sum()<110 or obd(p)>.82:continue
        pp=np.pad(p,1)
        for it in(1,2,3,4,5):
            e=nd.binary_erosion(pp,iterations=it);l3,n3=nd.label(e);z=np.bincount(l3.ravel());g=[t for t in range(1,n3+1) if z[t]>=max(8,30-6*it)]
            if len(g)<2:continue
            kp=np.where(np.isin(l3,g),l3,0);ix=nd.distance_transform_edt(kp==0,return_distances=False,return_indices=True);w=kp[ix[0],ix[1]][1:-1,1:-1]
            if min((p&(w==t)).sum() for t in g)<34:continue
            for t in g[1:]:
                nn+=1;q=p&(w==t);l[s][q]=nn;zz,xx=np.nonzero(q);b=(slice(s[0].start+zz.min(),s[0].start+zz.max()+1),slice(s[1].start+xx.min(),s[1].start+xx.max()+1));fr.append((nn,b))
            fr.append((k,s));ns+=1;break
    print('rozdělení',ns)
    for k,s in enumerate(nd.find_objects(l),1):
        if s is None:continue
        p=l[s]==k;A=int(p.sum())
        if A<30:continue
        zz,xx=np.nonzero(p);P=np.stack([xx+s[1].start-3500+.5,zz+s[0].start-6800+.5],1);c=P.mean(0);h=float(np.median(H[s][p]));col=np.median(O[s][p],0);sm=col.sum();rg=float(np.median(ro[s][p]))
        ed=lambda a:(lambda q:(np.quantile(q,.985,0)-np.quantile(q,.015,0)+1))(P@rot(a))
        f=lambda a:float(np.prod(ed(a)));an=np.radians(np.arange(0,90,1));v=np.array([f(a) for a in an]);a0=float(an[v.argmin()]);best=v.min()
        cand=[]
        dd,ii=KB.query(c,k=3,distance_upper_bound=45);cand+=[BA[t] for x,t in zip(dd,ii) if np.isfinite(x)]
        dd,ii=KR.query(c,k=1,distance_upper_bound=50)
        if np.isfinite(dd):cand.insert(0,RA[ii])
        tol=1.12 if A<80 else 1.06 if A<250 else 1.015
        for a in cand:
            if f(a)<best*tol:a0=float(a);break
        L=ed(a0);fill=A/np.prod(L);wmin=min(L)
        zi,xi=int((c[1]+6800)/10),int((c[0]+3500)/10);les=LES[max(0,zi-1):zi+2,max(0,xi-1):xi+2].mean()
        if fill<(.28 if A>450 else .55):no('tvar');continue
        if wmin<3.4 or max(L)/wmin>12:no('úzké');continue
        if les>.3 and (sm<330 or A<60):no('les');continue
        if sm<135 and (rg>.12 or les>0 or A<45):no('stín');continue
        if sm<230 and rg>.2:no('tmavé hrbolaté');continue
        if M4[s][p].mean()>.35 and (A<70 or wmin<5):no('okraj domu');continue
        if wmin<4.6 and max(L)>9 and h<4.4 and PV[int((c[1]+6800)/2),int((c[0]+3500)/2)]==1 and A<90:no('kamion');continue
        if h<3.6 and A>900:no('hromada');continue
        if col[0]-col[2]>38 and h<4.5 and A>300 and rg>.1:no('hromada');continue
        q=P@rot(a0);lo=np.quantile(q,.015,0)-.5;hi=np.quantile(q,.985,0)+.5
        if fill>.84 or A<75:
            k2=np.sqrt(max(.75,min(1,A/np.prod(hi-lo))));mid=(lo+hi)/2;hf=(hi-lo)/2*k2;polys=[box(*(mid-hf),*(mid+hf))]
        else:
            w=np.ceil(hi-lo).astype(int)+8;yy,xx2=np.mgrid[0:w[1],0:w[0]];C=(np.stack([xx2+lo[0]-3.5,yy+lo[1]-3.5],-1)@rot(a0).T);ix=np.clip((C[...,0]+3500).astype(int),0,7499);iz=np.clip((C[...,1]+6800).astype(int),0,9999);R=l[iz,ix]==k
            R=nd.binary_closing(R,np.ones((5,5)));R=nd.binary_opening(R,np.ones((4,4)));l2,n2=nd.label(R)
            if not n2:no('tvar');continue
            z=np.bincount(l2.ravel());z[0]=0;R=l2==z.argmax()
            u=unary_union([box(lo[0]-4+a,lo[1]-4+b,lo[0]-4+a+e,lo[1]-4+b+1) for b in range(w[1]) for a,e in [(int(t[0]),len(t)) for t in np.split(np.flatnonzero(R[b]),np.flatnonzero(np.diff(np.flatnonzero(R[b]))>1)+1) if len(t)]])
            u=prav(np.array(Polygon(u.exterior if u.geom_type=='Polygon' else max(u.geoms,key=lambda x:x.area).exterior).simplify(.01).exterior.coords)[:-1]);polys=[u] if u is not None and u.is_valid else []
            if not polys:
                k2=np.sqrt(max(.75,min(1,A/np.prod(hi-lo))));mid=(lo+hi)/2;hf=(hi-lo)/2*k2;polys=[box(*(mid-hf),*(mid+hf))]
        for u in polys:
            if u.area<26 or not u.is_valid:no('malé');continue
            r=(np.array(u.exterior.coords)[:-1]@rot(a0).T);A2=u.area
            kd='garage' if A2<42 or h<3.3 and A2<120 else 'hala' if A2>300 and h<16 else 'dum' if A2<300 and h<12 else 'blok'
            out.append([np.round(r,1).ravel().tolist(),kd,round(h,1),A])
    import collections
    print(len(out),collections.Counter(o[1] for o in out),sk,sum(o[3]>60 for o in out));json.dump(out,open('domy2.json','w'))
    json.dump({'b':[[0,0,'',None,[r[0]],0,0] for r in out]},open('domy2D.json','w'))
if KROK=='strechy':
    # tvar střechy každé budovy z DMP ČÚZK: 1 plochá, 2 sedlo podél delší strany, 3 sedlo napříč, 4 valba, 5 členitý půdorys (sklon od okraje); okap (abs. výška) a poměr převýšení ke zkřížené šířce
    import json,math,numpy as np,os,sys
    from PIL import Image,ImageDraw
    D=json.load(open('domy2D.json'))
    N=1250;S=np.full((8*N,6*N),-30000,'i2')
    for j in range(8):
        for i in range(6):S[j*N:(j+1)*N,i*N:(i+1)*N]=np.load(f'dsm/{i}_{j}.npy')
    def area(r):n=len(r);return sum(r[k]*r[(k+3)%n]-r[(k+2)%n]*r[k+1] for k in range(0,n,2))/2
    def mrect(r):
        P=np.array(r,float).reshape(-1,2);best=None
        for j in range(len(P)):
            d=P[(j+1)%len(P)]-P[j];L=math.hypot(*d)
            if L<.5:continue
            ux,uz=d/L;p=P[:,0]*ux+P[:,1]*uz;q=-P[:,0]*uz+P[:,1]*ux;A=(p.max()-p.min())*(q.max()-q.min())
            if best is None or A<best[0]-1e-9:best=(A,ux,uz,p.min(),p.max(),q.min(),q.max())
        return best
    def edist(X,Z,r):
        P=np.array(r,float).reshape(-1,2);d=np.full(X.shape,1e9)
        for j in range(len(P)):
            a=P[j];b=P[(j+1)%len(P)];v=b-a;L=v@v
            if L<1e-6:continue
            t=np.clip(((X-a[0])*v[0]+(Z-a[1])*v[1])/L,0,1);d=np.minimum(d,np.hypot(X-a[0]-t*v[0],Z-a[1]-t*v[1]))
        return d
    def fit(f,v):
        k=np.ones(len(v),bool)
        for _ in range(4):
            if f is None:c=(np.median(v[k]),0.)
            else:
                A=np.stack([np.ones(k.sum()),f[k]],1);s,*_r=np.linalg.lstsq(A,v[k],rcond=None);c=(s[0],s[1])
            res=np.abs(v-c[0]-(0 if f is None else c[1]*f));k=res<=np.quantile(res,.8)+1e-9
        return c,float(np.sqrt((res[k]**2).mean())),k
    def mode(v):
        s=np.sort(v);j=np.searchsorted(s,s+.8);n=j-np.arange(len(s));b=int(np.argmax(n));return float(np.median(s[b:j[b]])),n[b]/len(s)
    R={}
    for q,b in enumerate(D['b']):
        r=b[4][0]
        if len(r)<6:continue
        xs=r[0::2];zs=r[1::2];x0,x1,z0,z1=math.floor(min(xs))-1,math.ceil(max(xs))+2,math.floor(min(zs))-1,math.ceil(max(zs))+2
        if x0<-3500 or z0<-6800 or x1>=4000 or z1>=3200:continue
        K=2;im=Image.new('L',((x1-x0)*K,(z1-z0)*K));d=ImageDraw.Draw(im);d.polygon([((x-x0)*K,(z-z0)*K) for x,z in zip(xs,zs)],fill=1)
        for h in b[4][1:]:d.polygon([((h[k]-x0)*K,(h[k+1]-z0)*K) for k in range(0,len(h),2)],fill=0)
        m=np.asarray(im).reshape(z1-z0,K,x1-x0,K).sum((1,3))>=3
        A=S[z0+6800:z1+6800,x0+3500:x1+3500]/100.
        iz,ix=np.nonzero(m)
        if len(iz)<6:continue
        X=ix+x0+.5;Z=iz+z0+.5;v=A[iz,ix]
        if (v<-250).any():continue
        ed=edist(X,Z,r);u=ed>.9
        if u.sum()<8:u=ed>.4
        if u.sum()<6:u=ed>0
        X,Z,v,ed=X[u],Z[u],v[u],ed[u];M=mrect(r)
        if M is None or not len(v):continue
        _,ux,uz,a0,a1,b0,b1=M;fill=abs(area(r))/M[0];p=X*ux+Z*uz-(a0+a1)/2;w=-X*uz+Z*ux-(b0+b1)/2;la,lb=a1-a0,b1-b0
        if la<lb:p,w,la,lb=w,p,lb,la   # p podél delší strany
        c0,e0,_=fit(None,v);best=(1,c0[0],0,e0);md,fr=mode(v)
        if len(v)>=24 and lb>4.5:
            C=[]
            if fill>.72:C=[(2,1-2*np.abs(w)/lb,lb),(3,1-2*np.abs(p)/la,la),(4,np.minimum(lb/2-np.abs(w),la/2-np.abs(p))/(lb/2),lb)]
            else:C=[(5,np.minimum(ed,6)/6,12)]
            for t,f,W in C:
                c,e,k=fit(f,v)
                if c[1]>.09*W and c[1]<1.1*W and e<best[3]*(.72 if best[0]==1 else .93):best=(t,c[0],c[1]/W,e)
        t,ev,rk,e=best
        if t==1:ev=md if fr>.35 else c0[0]
        R[q]=[t,round(ev,2),round(rk,3),round(e,2),round(fr,2),len(v),round(fill,2),round(float(np.quantile(v,.1)),1),round(float(np.quantile(v,.9)),1)]
    json.dump(R,open('str2.json','w'));import collections;print(len(R),collections.Counter(r[0] for r in R.values()))
if KROK=='barvy':
    import json,math,numpy as np
    from PIL import Image,ImageDraw
    D=json.load(open('domy2D.json'));O=np.zeros((20000,15000,3),np.uint8)
    for j in range(8):
        for i in range(6):O[j*2500:(j+1)*2500,i*2500:(i+1)*2500]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB'))
    T=np.zeros((15000,3),np.uint8);n=0
    for q,b in enumerate(D['b']):
        r=b[4][0];P=[((r[k]+3500)*2,(r[k+1]+6800)*2) for k in range(0,len(r),2)];x0,x1=int(min(p[0] for p in P)),int(max(p[0] for p in P))+1;z0,z1=int(min(p[1] for p in P)),int(max(p[1] for p in P))+1
        if x0<0 or z0<0 or x1>=15000 or z1>=20000:continue
        im=Image.new('L',(x1-x0,z1-z0));d=ImageDraw.Draw(im);d.polygon([(x-x0,z-z0) for x,z in P],fill=1);m=np.asarray(im).astype(bool)
        e=m.copy()
        for _ in range(2):
            f=e.copy();f[1:]&=e[:-1];f[:-1]&=e[1:];f[:,1:]&=e[:,:-1];f[:,:-1]&=e[:,1:]
            if f.sum()<20:break
            e=f
        v=O[z0:z1,x0:x1][e].astype(float)
        if len(v)<12:continue
        s=v.sum(1);k=v[(s>=np.quantile(s,.45))&(s<=np.quantile(s,.9))];c=np.median(k,0)       # osluněná část střechy bez světlíků a stínu
        if c.sum()<130:continue                      # celá ve stínu
        if 2*c[1]-c[0]-c[2]>14:continue               # zakrytá stromem
        T[q]=np.maximum(1,np.round(c));n+=1
    np.save('roofc2.npy',T);print(n);
if KROK=='zapis':
    # domy2.json + střechy + barvy -> zlin_domy.json: [[obrys v dm], druh 0 garáž 1 dům 2 hala 3 blok, střecha 1 plochá 2 sedlo 3 sedlo napříč 4 valba 5 křídla, výška okapu v dm nad náměstím Míru, sklon, barva]
    import json,numpy as np,collections
    B=json.load(open('domy2.json'));R=json.load(open('str2.json'));C=np.load('roofc2.npy');G=(np.load('dmr2.npy')-224.4413).astype('f4');out=[];sk=collections.Counter();nsp=0
    KD={'garage':0,'dum':1,'hala':2,'blok':3}
    def rucne(r):   # centrum a Racková jsou hotové podle fotek (nádraží, 34. budova, stadion, garáže…): tam jen ověřené dva kusy
        x=sum(r[::2])/len(r)*2;z=sum(r[1::2])/len(r)*2
        if any(abs(x-a)<12 and abs(z-b)<12 for a,b in((-328,510),(-404,-404))):return False
        return -900<x<450 and -650<z<650 or x<-2400 and z<-4600
    from shapely.geometry import Point
    from shapely.strtree import STRtree
    PK=[Polygon(np.array(r).reshape(-1,2)).buffer(0) for r in D['pk'] if len(r)>=6];TK=STRtree(PK)
    def vozidla(r,kd):   # zaparkované autobusy a kamiony
        if kd!=0 and kd!=1:return False
        P=Polygon(np.array(r).reshape(-1,2));c=P.centroid
        return 1895<c.x<2010 and -235<c.y<-40 and P.area<400 or P.area<160 and any(PK[i].contains(c) for i in TK.query(c))
    def add(r,kd,t,y,k,col):
        if vozidla(r,kd):sk['vozidla']+=1;return
        if rucne(r):sk['ručně hotové']+=1;return
        out.append([[int(round(v*10)) for v in r],kd,t,int(round(y*10)),round(k,2),''.join('%02x'%int(v) for v in col) if col.sum() else ''])
    for q,(r,kd,h,A) in enumerate(B):
        f=R.get(str(q))
        if not f:sk['bez střechy']+=1;continue
        t,y,k,e=f[:4];P=Polygon(np.array(r).reshape(-1,2));c=P.centroid;g=float(np.median([G[min(4999,max(0,int((z+6800)/2))),min(3749,max(0,int((x+3500)/2)))] for x,z in zip(r[::2],r[1::2])]))
        if kd in('hala','blok') and e>1.0 and P.is_valid:
            a=np.array(r).reshape(-1,2);d=np.roll(a,-1,0)-a;L=np.hypot(d[:,0],d[:,1]);X=pts(P)
            S2=cut(P,d[L.argmax()]/L.max(),3) if X else None
            if S2 and 2<=len(S2)<=8 and all(x[1]-g>1.8 for x in S2):
                nsp+=1
                for x in S2:add(np.array(x[0].simplify(.05).exterior.coords)[:-1].ravel().tolist(),KD[kd],1,x[1],0,C[q])
                continue
        if t==1 and e>2 and kd in('dum','garage'):sk['nerovné']+=1;continue
        if not 1.7<y-g<45:sk['výška']+=1;continue
        if t>1 and e>.8:t,k=1,0
        add(r,KD[kd],t,y,k,C[q])
    json.dump(out,open(HERE+'/zlin_domy.json','w'),separators=(',',':'));import os
    print(len(out),'děleno',nsp,sk,os.path.getsize(HERE+'/zlin_domy.json'),collections.Counter((o[1],o[2]) for o in out))
