"""Skutečné výšky modelu: DMR 5G ČÚZK (laserové měření) -> zlin_vysky.png.
Použití: python3 build_vysky.py stahni | mozaika | dalnice | proloz 10 60 | proloz 20 75 | vyrez | png   (pracuje v aktuální složce)
stahni  = dílky po 2 m ze služby ČÚZK (12 souborů v ./cuzk), mozaika = dmr2.npy,
dalnice = násypy a zářezy D49 (DMR je starší než stavba) podle povrchu DMP z ./dsm a osy ze ZABAGED ./cuzkv,
proloz  = nejmenší čtverce: síť KROK m sedí na ulice, chodníky, parkoviště a koleje; napříč nejvýš 2,5 %,
vyrez   = jemné výřezy 1 m s ostrou hranou opěrných zdí (nadjezd Gahurovy, snížené náměstí u třídy T. Bati, Svit, Jižní Svahy),
png     = obě sítě, výřezy a tabulka střech (strechy.npy) do jednoho PNG (R*256+G-32768 = centimetry vůči náměstí Míru, 224,44 m n. m.)."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
if sys.argv[1]=='stahni':
    import math,subprocess,os,sys
    from concurrent.futures import ThreadPoolExecutor
    LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540
    S=2;N=1250;D='cuzk/';os.makedirs(D,exist_ok=True)
    def job(a):
        i,j=a;x0=-3501+i*N*S;z0=-6801+j*N*S;f=f'{D}t_{i}_{j}.tif'
        if os.path.exists(f) and os.path.getsize(f)==6555206:return a,'mam'
        b=(LON0+x0/KX,LAT0-(z0+N*S)/KY,LON0+(x0+N*S)/KX,LAT0-z0/KY)
        u='https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer/exportImage?bbox='+','.join('%.8f'%v for v in b)+f'&bboxSR=4326&imageSR=4326&size={N},{N}&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image'
        r=subprocess.run(['curl','-sL','-m','80','-o',f,'-w','%{http_code} %{size_download} %{content_type}',u],capture_output=True,text=True);return a,r.stdout
    with ThreadPoolExecutor(2) as e:
        for r in e.map(job,[(i,j) for j in range(4) for i in range(3)]):print(*r,flush=True)

elif sys.argv[1]=='mozaika':
    import numpy as np
    from PIL import Image
    G=np.zeros((5000,3750),'f4')
    for j in range(4):
        for i in range(3):G[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.asarray(Image.open(f'cuzk/t_{i}_{j}.tif'))
    np.save('dmr2.npy',G)

elif sys.argv[1]=='dalnice':
    # niveleta po 5 m: medián DMP napříč oběma pásy mimo mosty, na mostech přímka mezi předpolími; svahy = DMP bez stromů a strojů
    import numpy as np,json
    from scipy import ndimage as nd
    if not os.path.exists('dmr2_puv.npy'):os.rename('dmr2.npy','dmr2_puv.npy')
    G=np.load('dmr2_puv.npy');B0=224.4413;S=np.zeros((10000,7500),'f4')
    for j in range(8):
        for i in range(6):S[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100
    lin=lambda r:np.array(r,float).reshape(-1,2)
    def body(P,k=2.):
        o=[]
        for a,b in zip(P,P[1:]):
            n=max(1,int(np.hypot(*(b-a))//k));o+=[a+(b-a)*q/n for q in range(n)]
        return np.array(o+[P[-1]])
    Z=[(a,lin(r)) for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_79.json')) for r in g if (a.get('silnice') or '').startswith('D49 ')]
    A,C=[body(r) for a,r in Z];C=C[::-1] if np.hypot(*(A[0]-C[0]))>200 else C
    from scipy.spatial import cKDTree as KD
    d,i=KD(C).query(A);M=(A+C[i])/2                        # střed mezi pásy
    M=M[(M[:,1]>-6795)&(M[:,0]>-3495)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(M,axis=0).T))]
    q=np.arange(0,s[-1],5.);M=np.c_[np.interp(q,s,nd.gaussian_filter1d(M[:,0],3)),np.interp(q,s,nd.gaussian_filter1d(M[:,1],3))];t=np.gradient(M,axis=0);t/=np.hypot(*t.T)[:,None];n=np.c_[-t[:,1],t[:,0]]
    sv=lambda P:nd.map_coordinates(S,[P[...,1]+6800-.5,P[...,0]+3500-.5],order=1,mode='nearest')
    y=np.median(sv(M[:,None]+n[:,None]*np.arange(-12,13,1.)[None,:,None]),1)
    BR=[lin(r) for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_73.json')) for r in g];on=np.zeros(len(M),bool);near=on.copy();yd={}
    for r in BR:
        D,k=KD(M).query(r)
        if D.max()>14 or np.hypot(*(r[-1]-r[0]))<25:continue
        a,b=sorted((k[0],k[-1]));on[a:b+1]=1;near[max(0,a-8):b+9]=1
        L=body(r);u=(L[1:]-L[:-1]);u=np.r_[u,u[-1:]];u/=np.hypot(*u.T)[:,None];v=np.median(sv(L[:,None]+np.c_[-u[:,1],u[:,0]][:,None]*np.arange(-3,3.1)[None,:,None]),1);v=v[len(v)//8:-(len(v)//8) or None];kk=KD(M).query(L)[1][len(L)//8:][:len(v)]
        X=np.arange(len(v));c=None                         # most platí, jen když už při měření stál (body leží na přímce)
        for a in range(0,len(v),3):
            for b in range(a+len(v)//3,len(v),3):
                e=abs(v-(v[a]+(v[b]-v[a])*(X-a)/(b-a)))<.35
                if c is None or e.sum()>c[0]:c=(e.sum(),np.polyfit(X[e],v[e],1) if e.sum()>4 else None)
        if c is None or c[0]<.65*len(v):continue
        v=np.polyval(c[1],X)
        for a,b in zip(kk,v):yd.setdefault(a,[]).append(b)
    g=y.copy();g[near]=np.nan
    for k,v in yd.items():
        if np.ptp(v)<1.6:g[k]=max(v)
    ok=~np.isnan(g);g=np.interp(np.arange(len(g)),np.flatnonzero(ok),g[ok]);g=nd.median_filter(g,9,mode='nearest');g=nd.gaussian_filter1d(g,7,mode='nearest')
    np.save('d49_niveleta.npy',np.c_[M,g,on])
    zz,xx=np.mgrid[0:5000,0:3750];X=xx*2-3500.;Zc=zz*2-6800.;T=KD(M);box=(X>M[:,0].min()-60)&(X<M[:,0].max()+60)&(Zc>M[:,1].min()-60)&(Zc<M[:,1].max()+60)
    P=np.c_[X[box],Zc[box]];d,k=T.query(P,distance_upper_bound=60);ok=d<60;P=P[ok];d=d[ok];k=k[ok];iz,ix=np.nonzero(box);iz=iz[ok];ix=ix[ok]
    low=nd.grey_opening(S[::2,::2],size=(9,9));bg=G[iz,ix]-B0;sl=np.minimum(low[iz,ix],bg+np.maximum(0,(g[k]-bg)*np.clip((45-d)/28,0,1)));sl=np.where(low[iz,ix]<bg,np.maximum(low[iz,ix],bg+(g[k]-bg)*np.clip((45-d)/28,0,1)),np.maximum(sl,bg))
    e=np.clip((d-16)/4,0,1);h=g[k]*(1-e)+sl*e;w=np.clip((58-d)/12,0,1);h=bg+(h-bg)*w
    end=(k==0)|(k==len(M)-1);h=np.where(on[k]|end,bg,h);G=G.copy();G[iz,ix]=h+B0;np.save('dmr2.npy',G)
    print('niveleta',len(M)*5,'m, od',g.min().round(1),'do',g.max().round(1),'největší sklon %',(np.abs(np.diff(g)).max()/5*100).round(1),'mosty',int(on.sum())*5,'m, změna terénu',(h-bg).min().round(1),(h-bg).max().round(1))

elif sys.argv[1]=='proloz':
    # proložení sítě terénu (STEP m) přesným DMR 5G; výstup fit_STEP.npy (m nad základem)
    import numpy as np,json,math,sys,scipy.sparse as sp,scipy.sparse.linalg as sl,time
    from PIL import Image,ImageDraw
    T=time.time();ST=int(sys.argv[2]);G=np.load('dmr2.npy').astype('f8');D=json.load(open(HERE+'/zlin.json'))
    X0,Z0=-3500,-6800;nx=7500//ST+1;nz=10000//ST+1
    def h(x,z):
        fx=np.clip((x-X0)/2,0,3748.99);fz=np.clip((z-Z0)/2,0,4998.99);i=fx.astype(int);j=fz.astype(int);u=fx-i;v=fz-j
        return (G[j,i]*(1-u)+G[j,i+1]*u)*(1-v)+(G[j+1,i]*(1-u)+G[j+1,i+1]*u)*v
    B=float(h(np.array([0.]),np.array([0.]))[0]);G-=B
    # masky (4 m rastr): řeky, nádrže a zářez podjezdu se neprokládají – koryta a podjezd model hloubí sám
    S=4;W,Hh=7500//S,10000//S;im=Image.new('L',(W,Hh),0);dr=ImageDraw.Draw(im);tp=lambda l:[((l[k]-X0)/S,(l[k+1]-Z0)/S) for k in range(0,len(l),2)]
    for r in D['w']:
        o=r[0];a=sum(o[k]*o[(k+3)%len(o)]-o[(k+2)%len(o)]*o[k+1] for k in range(0,len(o),2))/2
        if abs(a)>250:dr.polygon(tp(o),fill=1);dr.line(tp(o)+tp(o)[:1],fill=1,width=5)
    for q in D['wl']:
        cl,w,l,tu=q[0],q[1],q[2],q[3] if len(q)>3 else None
        if tu:continue
        dr.line(tp(l),fill=1,width=max(1,round((w+18 if cl=='river' else 5)/S)))
    UP=[200.8,-294.6,212.8,-321.2,225.8,-347.3,252.4,-401.5,260.3,-417.9];dr.line(tp(UP),fill=1,width=round(38/S))
    M=np.asarray(im)>0
    I,J,V,Y=[],[],[],[];nr=0
    def add(x,z,y,w):          # bod: výška sítě v (x,z) = y
        global nr
        fx=np.clip((x-X0)/ST,0,nx-1.001);fz=np.clip((z-Z0)/ST,0,nz-1.001);i=fx.astype(int);j=fz.astype(int);u=fx-i;v=fz-j;k=j*nx+i;lo=u+v<=1;n=len(x);r=np.arange(nr,nr+n);w=np.broadcast_to(np.asarray(w,float),(n,))
        a=np.where(lo,k,k+nx+1);wa=np.where(lo,1-u-v,u+v-1);b=np.where(lo,k+1,k+nx);wb=np.where(lo,u,1-u);c=np.where(lo,k+nx,k+1);wc=np.where(lo,v,1-v)
        for q,t in((a,wa),(b,wb),(c,wc)):I.append(r);J.append(q);V.append(t*w)
        Y.append(y*w);nr+=n
    xx,zz=np.meshgrid(X0+np.arange(W)*S+S/2,Z0+np.arange(Hh)*S+S/2);k=~M;x,z=xx[k],zz[k];add(x,z,h(x,z),1.)
    big=('primary','secondary','tertiary','residential','unclassified','living_street');sm=('service','footway','pedestrian','cycleway')
    P=[];cr=[]
    UL=[r[:4] for r in json.load(open(HERE+'/zlin_ulice.json'))] if os.path.exists(HERE+'/zlin_ulice.json') else []
    if os.path.exists('d49_niveleta.npy'):
        Q=np.load('d49_niveleta.npy')
        for a,b in zip(Q,Q[1:]):
            if not(a[3] or b[3]):UL.append(['primary',26,None,[a[0],a[1],b[0],b[1]]])
    for cl,w,_,l in [r[:4] for r in D['r']]+UL:            # všechny ulice i chodníky, pojmenované i bezejmenné
        if not cl.startswith(big+sm):continue
        B2=cl.startswith(big);e=(w or 5)/2;o=e+1.6 if B2 else max(1.1,e)
        for q in range(0,len(l)-3,2):
            dx,dz=l[q+2]-l[q],l[q+3]-l[q+1];L=math.hypot(dx,dz)
            if L<1:continue
            ux,uz=dx/L,dz/L
            for t in np.arange(min(2,L/2),L,4):
                x,z=l[q]+ux*t,l[q+1]+uz*t
                if not(-3480<x<3980 and -6780<z<3180):continue
                i,j=int((x-X0)/S),int((z-Z0)/S)
                if M[j,i]:continue
                P.append((x,z,-uz*o,ux*o,3.2 if B2 else 1.7))
    P=np.array(P);x,z,px,pz,w=P.T;c=h(x,z);e1=h(x+px,z+pz);e2=h(x-px,z-pz);m=(c+e1+e2)/3
    # příčný sklon ulice nejvýš 3 %: rozdíly u paty svahu a zdí patří mimo chodník
    lim=.03*np.hypot(px,pz);add(x,z,m,w);add(x+px,z+pz,m+np.clip(e1-m,-lim,lim),w);add(x-px,z-pz,m+np.clip(e2-m,-lim,lim),w)
    def add2(xa,za,xb,zb,y,w):
        global nr
        n0=nr;add(xa,za,y*0,w);n=len(xa);k=len(I);add(xb,zb,y*0,-w)
        for q in range(k,len(I)):I[q]=I[q]-n
        nr=n0+n;Y.pop();Y[-1]=y*w
    lim2=.025*2*np.hypot(px,pz);add2(x+px,z+pz,x-px,z-pz,np.clip(e1-e2,-lim2,lim2),np.where(w>3,95.,float(sys.argv[3]))/(2*np.hypot(px,pz)))
    # koleje na náspu (v zářezu podjezdu výška mostu z obou stran: -6,4 m)
    P2=[]
    for cl,w,br,l in D['r']:
        if cl!='rail':continue
        for q in range(0,len(l)-3,2):
            dx,dz=l[q+2]-l[q],l[q+3]-l[q+1];L=math.hypot(dx,dz)
            for t in np.arange(2,L,5):
                x,z=l[q]+dx*t/L,l[q+1]+dz*t/L
                if -3480<x<3980 and -6780<z<3180:
                    up=170<x<290 and -400<z<-310;m0=M[int((z-Z0)/S),int((x-X0)/S)]
                    if up or not m0:P2.append((x,z,-6.4 if up else float(h(np.array([x]),np.array([z]))[0])))
    P2=np.array(P2);add(P2[:,0],P2[:,1],P2[:,2],3.)
    # parkoviště
    im2=Image.new('L',(W,Hh),0);d2=ImageDraw.Draw(im2)
    for r in D['pk']:d2.polygon(tp(r),fill=1)
    k=(np.asarray(im2)>0)&~M;x,z=xx[k],zz[k];add(x,z,h(x,z),1.6)
    A=sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(nr,nx*nz));y=np.concatenate(Y)
    d=lambda n:sp.diags([1,-2,1],[0,1,2],shape=(n-2,n));R=sp.vstack([sp.kron(sp.eye(nz),d(nx)),sp.kron(d(nz),sp.eye(nx))]).tocsr()
    lam=.12*(ST/S)**1;N=(A.T@A+lam**2*(R.T@R)).tocsr();b=A.T@y
    g0=h(np.repeat((X0+np.arange(nx)*ST)[None],nz,0).ravel().astype(float),np.repeat((Z0+np.arange(nz)*ST)[:,None],nx,1).ravel().astype(float))
    mm=sp.diags(1/N.diagonal());sol,info=sl.cg(N,b,x0=g0,M=mm,maxiter=1500,rtol=1e-6)
    np.save(f'fit_{ST}.npy',sol.reshape(nz,nx));f=sol
    def q(x,z):
        global I,J,V,Y,nr
        I,J,V,Y,nr=[],[],[],[],0;add(x,z,x*0,1.);return sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(len(x),nx*nz))@f
    x,z,px,pz,w=P.T;r=q(x,z)-m;xs=abs(q(x+px,z+pz)-q(x-px,z-pz))/(2*np.hypot(px,pz));k=w>3
    p=lambda a:np.percentile(a,[50,80,90,95,99]).round(3)
    print(ST,'krok; cg',info,'základ',round(B,2),'odchylka výšky ulic',p(abs(r[k])),'chodníků',p(abs(r[~k])),'příčný sklon ulic',p(xs[k]),'chodníků',p(xs[~k]),'skutečný',p(abs(e1-e2)[k]/(2*np.hypot(px,pz)[k])),round(time.time()-T),'s')

elif sys.argv[1]=='vyrez':
    # jemné výřezy 1 m u opěrných zdí: DMR 5G, hrana zdi ostře (nahoře rovně po zeď, dole rovně od zdi); další zeď = další řádek v PATCH (a v GPS v index.html)
    import numpy as np,math
    # x0,z0,x1,z1, posun v PNG u,v; zdi: lomená čára, vzdálenost nahoru a dolů, odkud se bere čistá výška
    PATCH=[
     dict(b=(-570,-310,-460,-180),uv=(400,0),w=[((-469.8,-203.3),(-470.9,-206.3),(-474.1,-213.2),(-477.5,-219.6),(-482.0,-230.5),(-485.9,-237.0),(-490.4,-243.9),(-497.0,-250.8),(-503.7,-256.6),(-511.2,-264.3),(-515.7,-267.9),(-521.8,-265.6),(-527.6,-271.7),(-531.4,-275.7))],t=(4.6,4.6)),
     dict(b=(-440,-50,-370,70),uv=(520,0),w=[((-390.5,60.0),(-393.5,50.0),(-396.8,41.0),(-398.6,33.1),(-401.5,25.7),(-407.9,11.1),(-414.3,-3.6),(-420.7,-18.3),(-423.6,-25.0),(-405.0,-36.0),(-401.0,-30.5),(-397.0,-27.0),(-392.0,-25.0),(-387.0,-25.8),(-381.5,-26.6),(-378.2,-30.0),(-377.2,-36.0),(-377.0,-42.0))],t=(4.6,9.0)),
     # snížené náměstí u třídy T. Bati (podchod), Svit u 13. budovy, čtyři zdi na sídlišti Jižní Svahy
     dict(b=(-530,260,-400,340),uv=(600,0),w=[((-490.0,327.5),(-481.5,322.8),(-470.0,318.6),(-456.7,312.9),(-444.4,304.8),(-432.2,297.4),(-424.4,290.6))],t=(3.2,3.6)),
     dict(b=(-670,110,-610,180),uv=(400,135),w=[((-645.3,129.0),(-636.3,156.0))],t=(4.6,4.6)),
     dict(b=(-590,-880,-550,-810),uv=(465,135),w=[((-567.6,-855.0),(-567.6,-833.0))],t=(3.6,3.6)),
     dict(b=(570,-1310,640,-1270),uv=(510,135),w=[((586.0,-1292.6),(622.0,-1292.6))],t=(3.6,3.0)),
     dict(b=(560,-1420,620,-1380),uv=(585,135),w=[((571.0,-1397.6),(605.0,-1397.6))],t=(3.0,2.6)),
     dict(b=(-700,-1110,-650,-1040),uv=(650,135),w=[((-659.0,-1090.0),(-680.2,-1088.5),(-677.0,-1057.8),(-667.5,-1058.5))],t=(3.6,3.6)),
    ]
    def side(W,x,z):
        b=None;s0=0
        for (ax,az),(bx,bz) in zip(W,W[1:]):
            dx,dz=bx-ax,bz-az;L=math.hypot(dx,dz);t=((x-ax)*dx+(z-az)*dz)/L/L;tc=min(1,max(0,t))
            d=math.hypot(x-ax-dx*tc,z-az-dz*tc);sg=1 if (dx*(z-az)-dz*(x-ax))>0 else -1
            if b is None or d<abs(b[0])-1e-9:b=(d*sg,s0+t*L,(dx/L,dz/L))
            s0+=L
        return b,s0
    if True:
        G=np.load('dmr2.npy')-224.4413;F=np.load('fit_10.npy').astype(float)
        def h(x,z):
            fx=(x+3500)/2-.5;fz=(z+6800)/2-.5;i=int(fx);j=int(fz);a=fx-i;b=fz-j
            return (G[j,i]*(1-a)+G[j,i+1]*a)*(1-b)+(G[j+1,i]*(1-a)+G[j+1,i+1]*a)*b
        def hs(x,z):return sum(h(x+a,z+b)*w for a,b,w in((0,0,2),(1.5,0,1),(-1.5,0,1),(0,1.5,1),(0,-1.5,1)))/6
        def c(x,z):
            fx=(x+3500)/10;fz=(z+6800)/10;i=int(fx);j=int(fz);fx-=i;fz-=j;g=F
            return g[j,i]+(g[j,i+1]-g[j,i])*fx+(g[j+1,i]-g[j,i])*fz if fx+fz<=1 else g[j+1,i+1]+(g[j+1,i]-g[j+1,i+1])*(1-fx)+(g[j,i+1]-g[j+1,i+1])*(1-fz)
        sm=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t)
        for n,p in enumerate(PATCH):
            X0,Z0,X1,Z1=p['b'];P=np.zeros((Z1-Z0+1,X1-X0+1));tT,tB=p['t']
            for W in p['w']:      # orientace: kladná strana = nahoře
                q=sum(hs((a[0]+b[0])/2-(b[1]-a[1])/math.dist(a,b)*6,(a[1]+b[1])/2+(b[0]-a[0])/math.dist(a,b)*6)-hs((a[0]+b[0])/2+(b[1]-a[1])/math.dist(a,b)*6,(a[1]+b[1])/2-(b[0]-a[0])/math.dist(a,b)*6) for a,b in zip(W,W[1:]))
                p.setdefault('sg',[]).append(1 if q>0 else -1)
            for j in range(P.shape[0]):
                for i in range(P.shape[1]):
                    x,z=X0+i,Z0+j;v=hs(x,z)
                    for W,o in zip(p['w'],p['sg']):
                        (d,s,(ux,uz)),LL=side(W,x,z);d*=o;nx,nz=-uz*o,ux*o
                        T=tT if d>0 else tB;tgt=T if d>0 else -T
                        if abs(d)<T+.4 and -3<s<LL+3:
                            a,b=x+nx*(tgt-d),z+nz*(tgt-d);a2,_=side(W,a,b)
                            if (a2[0]*o>0)==(d>0):
                                k=sm((s+3)/3.5)*sm((LL+3-s)/3.5);v+=(hs(a,b)-v)*k*(1 if abs(d)<T-1 else (T+.4-abs(d))/1.4)
                            elif d>0:pass
                    e=min(i,j,P.shape[1]-1-i,P.shape[0]-1-j);b0=c(min(x,X1-.001),min(z,Z1-.001));P[j,i]=b0+(v-b0)*sm(e/(12 if n==0 else 6 if n<3 else 5))
            np.save(f'patch{n}.npy',P);print(n,P.shape,p['sg'],round(P.min(),1),round(P.max(),1))

elif sys.argv[1]=='png':
    import numpy as np
    from PIL import Image
    a=np.load('fit_10.npy');b=np.load('fit_20.npy');o=np.zeros((1001+501,751,3),np.uint8)
    def e(q):u=(np.round(q*100).astype(int)+32768);assert u.min()>=0 and u.max()<65536;return np.stack([u>>8,u&255,u*0],-1).astype(np.uint8)
    o[:1001]=e(a);o[1001:,:376]=e(b)
    for n,(u,v) in enumerate([(400,0),(520,0),(600,0),(400,135),(465,135),(510,135),(585,135),(650,135)]):P=np.load(f'patch{n}.npy');o[1001+v:1001+v+P.shape[0],u:u+P.shape[1]]=e(P)   # jemné výřezy 1 m, posun u,v jako v GPS
    o[1462:1502,376:751]=np.load(HERE+'/strechy.npy').reshape(40,375,3)   # výšky a tvary střech budov (build_strechy.py)
    o[1422:1462,376:751]=np.load(HERE+'/strechy_barvy.npy').reshape(40,375,3)   # barvy střech z ortofota (build_stromy.py barvy)
    Image.fromarray(o,'RGB').save(HERE+'/zlin_vysky.png',optimize=True)
