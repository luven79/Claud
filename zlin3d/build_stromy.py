"""Skutečné stromy a barvy střech z dat ČÚZK.
Použití: python3 build_stromy.py ortofoto | hledej | vyber | barvy   (aktuální složka; předtím build_vysky.py stahni+mozaika a build_strechy.py stahni)
ortofoto = 48 dílků po 1250 m, 0,5 m/px do ./ort,
hledej   = vrcholy povrchu DMP − DMR mimo budovy, zeleň podle ortofota: poloha, výška, poloměr koruny, jehličnan -> trees.npy,
vyber    = proředění uvnitř porostů, pořadí podle důležitosti -> zlin_stromy.png (2 pixely = 6 bajtů na strom:
           x 14 b po 0,5 m, z 15 b, výška 6 b po 0,6 m, poloměr 4 b po 0,45 m, jehličnan 1 b, odstín 8 b),
barvy    = medián osluněné části každé střechy -> strechy_barvy.npy (vloží se do zlin_vysky.png)."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));KROK=sys.argv[1]
if KROK=='ortofoto':
    os.makedirs('ort',exist_ok=True)
    import math,subprocess,os
    from concurrent.futures import ThreadPoolExecutor
    LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;N=1250
    R=6378137;mx=lambda lo:R*math.radians(lo);my=lambda la:R*math.log(math.tan(math.pi/4+math.radians(la)/2))
    def job(a):
        i,j=a;f=f'ort/{i}_{j}.jpg'
        if os.path.exists(f) and os.path.getsize(f)>50000:return a,'mam'
        x0=-3500+i*N-.75;z0=-6800+j*N+.35;b=(mx(LON0+x0/KX),my(LAT0-(z0+N)/KY),mx(LON0+(x0+N)/KX),my(LAT0-z0/KY))
        u='https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export?bbox='+','.join('%.3f'%v for v in b)+'&bboxSR=3857&imageSR=3857&size=2500,2518&format=jpg&f=image'
        # posun jako u laseru; výřez je v EPSG:3857 o 0,7 % vyšší než širší, čtvercový obrázek by server roztáhl do stran (na kraji dílku až 4 m)
        r=subprocess.run(['curl','-sL','-m','90','-o',f,'-w','%{http_code} %{size_download} %{content_type}',u],capture_output=True,text=True).stdout
        from PIL import Image
        Image.open(f).convert('RGB').resize((2500,2500),Image.BICUBIC).save(f,quality=94);return a,r
    with ThreadPoolExecutor(2) as e:
        for r in e.map(job,[(i,j) for j in range(8) for i in range(6)]):print(*r,flush=True)
elif KROK=='hledej':
    import json,math,numpy as np,time
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    Image.MAX_IMAGE_PIXELS=None
    T0=time.time();N=1250
    D=json.load(open(HERE+'/zlin.json'));T=np.load(HERE+'/strechy.npy')
    D['b']+=[[0,0,'',None,[[v/10 for v in o[0]]]] for o in json.load(open(HERE+'/zlin_domy.json'))['n']]   # i doplněné stavby
    G=(np.load('dmr2.npy')-224.4413).astype('f4')
    BM=Image.new('L',(7500,10000));d=ImageDraw.Draw(BM)
    for q,b in enumerate(D['b']):
        if q<14730 and T[q,1]>>4==7:continue
        d.polygon([(b[4][0][k]+3500,b[4][0][k+1]+6800) for k in range(0,len(b[4][0]),2)],fill=1)
    BM=np.asarray(BM).astype(bool)
    L=[];RC=np.zeros((15000,3),np.uint8);cnt=0
    M=24
    def dsm(x0,z0,x1,z1):
        o=np.full((z1-z0,x1-x0),-300,'f4')
        for j in range(max(0,z0//N),min(8,(z1-1)//N+1)):
            for i in range(max(0,x0//N),min(6,(x1-1)//N+1)):
                t=np.load(f'dsm/{i}_{j}.npy',mmap_mode='r');a,b=max(x0,i*N),min(x1,(i+1)*N);c,e=max(z0,j*N),min(z1,(j+1)*N)
                o[c-z0:e-z0,a-x0:b-x0]=t[c-j*N:e-j*N,a-i*N:b-i*N]/100.
        return o
    for j in range(8):
        for i in range(6):
            x0,z0,x1,z1=max(0,i*N-M),max(0,j*N-M),min(7500,(i+1)*N+M),min(10000,(j+1)*N+M)
            S=dsm(x0,z0,x1,z1);h,w=S.shape
            yy,xx=np.mgrid[0:h,0:w];g=nd.map_coordinates(G,[(yy+z0+.5)/2-.5,(xx+x0+.5)/2-.5],order=1,mode='nearest')
            H=S-g;b=nd.binary_dilation(BM[z0:z1,x0:x1],iterations=1);H[b]=0;H=np.clip(H,0,45)
            im=Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((N,N),Image.BOX);R=np.zeros((h,w,3),'f4');ox,oz=i*N-x0,j*N-z0;R[oz:oz+N,ox:ox+N]=np.asarray(im)
            C=np.stack([nd.uniform_filter(R[...,k],3) for k in range(3)],-1)
            s=nd.gaussian_filter(H,.9);small=nd.maximum_filter(s,5)==s;big=nd.maximum_filter(s,footprint=np.hypot(*np.mgrid[-3:4,-3:4])<=3.2)==s
            pk=(s>2.6)&np.where(s>11,big,small)&~b;pk[:oz]=0;pk[oz+N:]=0;pk[:,:ox]=0;pk[:,ox+N:]=0
            br=C.sum(-1);gr=2*C[...,1]-C[...,0]-C[...,2];gm=nd.maximum_filter(gr,7);yl=C[...,0]-C[...,2]
            fr=(H>np.maximum(1.8,.35*s)).astype('f4')
            A5=nd.convolve(fr,(np.hypot(*np.mgrid[-5:6,-5:6])<=5).astype('f4'),mode='constant');A2=nd.uniform_filter(fr,3)
            mg=nd.minimum_filter(s,5);DN=nd.uniform_filter((H>4).astype('f4'),61)
            D2=np.hypot(*np.mgrid[-5:6,-5:6]);r2=((D2>1.6)&(D2<2.5)).astype('f4');r4=((D2>3.6)&(D2<4.6)).astype('f4')
            M2=nd.convolve(H,r2/r2.sum(),mode='constant');M4=nd.convolve(H,r4/r4.sum(),mode='constant');C5=np.stack([nd.uniform_filter(R[...,k],5) for k in range(3)],-1)
            for z,x in zip(*np.nonzero(pk)):
                dn=DN[z,x]
                if dn>.62 and z+z0-6800<-2600:continue          # souvislý les Mladcová–Racková má model vlastní
                hh=float(H[max(0,z-1):z+2,max(0,x-1):x+2].max());rr=math.sqrt(A5[z,x]/math.pi)
                if A2[z,x]<.6 or rr<1.1:continue                      # stožáry, dráty
                if not(gr[z,x]>7 and br[z,x]<430 or gr[z,x]>16 or gm[z,x]>14 and br[z,x]<330 and rr>1.8):continue       # jen zeleň
                q=C5[z,x];con=int(hh>7 and 95<q.sum()<215 and q[1]>=q[2]-3 and 2*q[1]-q[0]-q[2]<24 and .12*hh<hh-M2[z,x]<.42*hh and hh-M4[z,x]>.38*hh)
                L.append((x+x0-3500+.5,z+z0-6800+.5,hh,rr,con,s[z,x],dn,br[z,x],yl[z,x]))
        print(j,len(L),round(time.time()-T0,1),flush=True)
    np.save('trees.npy',np.array(L,'f4'))
elif KROK=='vyber':
    import numpy as np
    from PIL import Image
    L=np.load('trees.npy');rng=np.random.default_rng(3)
    x,z,h,r,c,s,dn,br,yl=L.T
    import json
    from PIL import ImageDraw
    from scipy import ndimage as nd
    D=json.load(open(HERE+'/zlin.json'));im=Image.new('L',(1500,2000));d=ImageDraw.Draw(im)
    D['b']+=[[0,0,'',None,[[v/10 for v in o[0]]]] for o in json.load(open(HERE+'/zlin_domy.json'))['n']]   # i doplněné stavby
    for b in D['b']:d.point((int((b[4][0][0]+3500)/5),int((b[4][0][1]+6800)/5)),fill=1)
    far=nd.distance_transform_edt(np.asarray(im)==0)*5;fb=far[np.clip(((z+6800)/5).astype(int),0,1999),np.clip(((x+3500)/5).astype(int),0,1499)]   # m od nejbližší budovy
    o=np.argsort(-(h+rng.random(len(h))*3));G={};K=[]
    for i in o:
        if fb[i]>250 and h[i]<4.5:continue
        d=(2.6 if dn[i]<.3 else 2.6+(dn[i]-.3)*(11 if fb[i]<70 else 17))+(1.5 if fb[i]>250 else 0)      # volná krajina každý strom, uvnitř porostu po 6–10 m a širší koruna
        cx,cz=int(x[i]//10),int(z[i]//10);ok=True
        for a in(-1,0,1):
            for b in(-1,0,1):
                for j in G.get((cx+a,cz+b),()):
                    if (x[j]-x[i])**2+(z[j]-z[i])**2<d*d:ok=False;break
                if not ok:break
            if not ok:break
        if ok:G.setdefault((cx,cz),[]).append(i);K.append(i)
    K=np.array(K);print(len(K),[(t,int((dn[K]<t).sum())) for t in(.3,.5,.7,1.1)])
    R=r[K]*np.where(dn[K]>.45,1+np.minimum(.7,(dn[K]-.45)*2),1)
    # pořadí = důležitost (telefon bere jen začátek): vysoké stromy v zástavbě napřed
    pr=np.minimum(h[K],14)*np.where(dn[K]<.45,1.6,.8)*np.where(fb[K]<70,1.5,np.where(fb[K]<200,1,.7))+np.where((fb[K]<70)&(dn[K]<.6),14,0)+rng.random(len(K))*6;q=np.argsort(-pr);K=K[q];R=R[q]
    X=np.round((x[K]+3500)*2).astype(int);Z=np.round((z[K]+6800)*2).astype(int);H=np.clip(np.round(h[K]/.6),0,63).astype(int);Q=np.clip(np.round((R-1)/.45),0,15).astype(int)
    tone=np.clip(np.floor((br[K]-90)/45),0,3).astype(int);C=c[K].astype(int)
    B=np.stack([X>>6,(X&63)<<2|Z>>13,(Z>>5)&255,(Z&31)<<3|H>>3,(H&7)<<5|Q<<1|C,tone],1).astype(np.uint8)
    B=B[:105000];n=len(B);W=512;rows=int(np.ceil(n*2/W));P=np.zeros((rows*W,3),np.uint8);P[:n*2]=B.reshape(-1,3);P=P.reshape(rows,W,3)
    Image.fromarray(P,'RGB').save(HERE+'/zlin_stromy.png',optimize=True);print(n,rows)
    np.save('treesel.npy',np.stack([x[K],z[K],h[K],R,C],1))
elif KROK=='barvy':
    import json,math,numpy as np
    from PIL import Image,ImageDraw
    D=json.load(open(HERE+'/zlin.json'));O=np.zeros((20000,15000,3),np.uint8)
    for j in range(8):
        for i in range(6):O[j*2500:(j+1)*2500,i*2500:(i+1)*2500]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB'))
    T=np.zeros((15000,3),np.uint8);n=0
    for q,b in enumerate(D['b']):
        r=b[4][0];P=[((r[k]+3502)*2,(r[k+1]+6801)*2) for k in range(0,len(r),2)];x0,x1=int(min(p[0] for p in P)),int(max(p[0] for p in P))+1;z0,z1=int(min(p[1] for p in P)),int(max(p[1] for p in P))+1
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
    np.save(HERE+'/strechy_barvy.npy',T);print(n);
