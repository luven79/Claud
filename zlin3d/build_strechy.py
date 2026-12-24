"""Výšky a tvary střech všech budov z povrchu DMP ČÚZK -> strechy.npy (vloží se do zlin_vysky.png příkazem build_vysky.py png).
Použití: python3 build_strechy.py stahni | tvary | tabulka   (pracuje v aktuální složce, potřebuje podsložku ./dsm)
stahni  = DMP po 1 m, 48 dílků, centimetry vůči náměstí Míru,
tvary   = na každý půdorys se proloží rovná, sedlová (podél / napříč), valbová střecha; vyhraje nejmenší odchylka -> str.json,
tabulka = 3 bajty na budovu; bl.json = {číslo: [typ, výška, terén u domu, podlaží]} vypsané z modelu (jen kvůli kontrole a doplnění domů pod stromy);
GONE    = budovy, které laser ani ortofoto neukazují (kurty, parkoviště, louky)."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));KROK=sys.argv[1]
if KROK=='stahni':
    os.makedirs('dsm',exist_ok=True)
    import math,subprocess,os,numpy as np
    from PIL import Image
    from concurrent.futures import ThreadPoolExecutor
    LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;N=1250
    def job(a):
        i,j=a;out=f'dsm/{i}_{j}.npy'
        if os.path.exists(out):return a,'mam'
        x0=-3500+i*N-.75;z0=-6800+j*N+.35;f=f'dsm/{i}_{j}.tif'   # server počítá v jiném systému: posun změřený proti půdorysům RÚIAN
        b=(LON0+x0/KX,LAT0-(z0+N)/KY,LON0+(x0+N)/KX,LAT0-z0/KY)
        u='https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp/ImageServer/exportImage?bbox='+','.join('%.8f'%v for v in b)+f'&bboxSR=4326&imageSR=4326&size={N},{N}&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image'
        r=subprocess.run(['curl','-sL','-m','90','-o',f,'-w','%{http_code} %{size_download}',u],capture_output=True,text=True).stdout
        try:A=np.asarray(Image.open(f)).astype('f8')-224.4413;np.save(out,np.round(np.clip(A,-300,300)*100).astype('i2'));os.remove(f);return a,r,round(A.min(),1),round(A.max(),1)
        except Exception as e:return a,r,str(e)[:80]
    with ThreadPoolExecutor(2) as e:
        for r in e.map(job,[(i,j) for j in range(8) for i in range(6)]):print(*r,flush=True)
elif KROK=='tvary':
    # tvar střechy každé budovy z DMP ČÚZK: 1 plochá, 2 sedlo podél delší strany, 3 sedlo napříč, 4 valba, 5 členitý půdorys (sklon od okraje); okap (abs. výška) a poměr převýšení ke zkřížené šířce
    import json,math,numpy as np,os,sys
    from PIL import Image,ImageDraw
    D=json.load(open(HERE+'/zlin.json'))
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
    json.dump(R,open('str.json','w'))
elif KROK=='tabulka':
    # str.json -> tabulka do PNG: 3 bajty na budovu (R,G: 12 bitů výška okapu v dm + 100 m, 4 bity typ; B: převýšení/šířka × 200)
    import json,math,numpy as np,collections
    D=json.load(open(HERE+'/zlin.json'))['b'];S=json.load(open('str.json'));bl=json.load(open('bl.json'))
    GONE=[7741,7465,11840,7562,7570,1346,12984,7609,1328,8686,1024,8416,8413,6101,7487,1213,2368,11630,8829,7574,3081,5760,4106,6346,4108,7229,12398,12399,13492,11688,8633,1101,9992,14125,7898,9764,6413,7458,1280,5709,7740,2512,14604,13925,7328,7664,7535,5361,1104,12744,7902,1050,4469]
    T=np.zeros((40*375,3),np.uint8);ok={};C={}
    for q,b in enumerate(D):
        r=S.get(str(q));o=b[4][0];C[q]=(sum(o[::2])/(len(o)//2),sum(o[1::2])/(len(o)//2))
        if not r or str(q) not in bl:continue
        t,ev,rk,e,fr,n=r[:6];gr=bl[str(q)][2]
        if not 1.5<ev-gr<110:continue
        if t==1 and e>.3 and fr<.5:continue          # stromy nebo nejasný tvar
        if t>1 and e>.55:continue
        ok[q]=(t,ev,rk)
    # domy zakryté stromy: podle nejbližších šesti změřených domů do 90 m, když se aspoň pět shodne na rovné střeše
    hs=[q for q in ok if bl[str(q)][0]=='house' and 50<S[str(q)][5]];P=np.array([C[q] for q in hs]);F=np.array([ok[q][0]==1 for q in hs]);hh=np.array([ok[q][1]-bl[str(q)][2] for q in hs]);nf=0
    for k,v in bl.items():
        q=int(k)
        if v[0]!='house' or q in ok:continue
        d=np.hypot(*(P-C[q]).T);j=np.argsort(d)[:6]
        if d[j[-1]]<90 and F[j].sum()>=5 and C[q][1]>-4300:ok[q]=(1,v[2]+float(np.median(hh[j][F[j]])),0);nf+=1
    for q,(t,ev,rk) in ok.items():
        a=int(round((ev+100)*10));assert 0<a<4096;T[q]=(a&255,(a>>8)|(t<<4),min(255,round(rk*200)))
    for q in GONE:T[q]=(0,7<<4,0)
    np.save(HERE+'/strechy.npy',T);print(len(ok),'změřeno; doplněno ze sousedů',nf,collections.Counter((bl[str(q)][0] if bl[str(q)][0] in('house','bata','brick','panelak','panel','obec','plain') else '-',v[0]) for q,v in ok.items()))
