"""Skutečný povrch země a lesy z ortofota a laseru ČÚZK.
Použití: python3 build_povrch.py barvy | tridy | odstiny | povrch | lesy   (v tomto pořadí, aktuální složka;
předtím build_vysky.py stahni+mozaika, build_strechy.py stahni a build_stromy.py ortofoto)
barvy   = barva země 2 m/px, zakrytá místa (budovy, stromy, stíny) doplněná z okolí -> ground.npy, groundbad.npy
tridy   = zpevněno / zeleň / hlína -> gcl.npy;  odstiny = odstíny trávy a polí -> gidx.npy
povrch  = trávníky z mapy, voda a stíny pryč, lesní půda -> zlin_povrch.png (paleta barev modelu)
lesy    = výška porostu a tón korun po 10 m -> zlin_lesy.png (výška/2 m v horních 5 bitech, tón v dolních 3)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));KROK=sys.argv[1]
if KROK=='barvy':
    # povrch terénu z ortofota: 2 m/px, 16 skutečných barev; stíny, stromy a budovy se doplní z okolí
    import json,numpy as np,time
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    T0=time.time();D=json.load(open(HERE+'/zlin.json'));T=np.load(HERE+'/strechy.npy');G=(np.load('dmr2.npy')-224.4413).astype('f4')
    D['b']+=[[0,0,'',None,[[v/10 for v in o[0]]]] for o in json.load(open(HERE+'/zlin_domy.json'))['n']]   # i doplněné stavby
    BM=Image.new('L',(3750,5000));d=ImageDraw.Draw(BM)
    for q,b in enumerate(D['b']):
        if q>=14730 or T[q,1]>>4!=7:d.polygon([((b[4][0][k]+3500)/2,(b[4][0][k+1]+6800)/2) for k in range(0,len(b[4][0]),2)],fill=1)
    BM=nd.binary_dilation(np.asarray(BM).astype(bool),iterations=1)
    O=np.zeros((5000,3750,3),'f4');S=np.zeros((5000,3750),'f4')
    for j in range(8):
        for i in range(6):
            O[j*625:(j+1)*625,i*625:(i+1)*625]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((625,625),Image.BOX))
            t=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100;S[j*625:(j+1)*625,i*625:(i+1)*625]=t.reshape(625,2,625,2).max((1,3))
    H=S-G;br=O.sum(2);sh=(br<175)&(O[...,1]<O[...,2]+5)|(br<105)
    bad=BM|(H>1.6)|sh;bad=nd.binary_dilation(bad,iterations=1);print('zakryto %.0f %%'%(100*bad.mean()),time.time()-T0)
    w=(~bad).astype('f4');A=np.zeros_like(O);W=np.zeros_like(w)
    for s in(0,1.2,3,8,25,80,200):          # doplnění děr od nejbližšího okolí
        if s==0:n,wn=O*w[...,None],w
        else:
            wn=nd.gaussian_filter(w,s,truncate=3);n=np.stack([nd.gaussian_filter(O[...,k]*w,s,truncate=3) for k in range(3)],-1)
        m=(W==0)&(wn>.03);A[m]=(n/np.maximum(wn,1e-6)[...,None])[m];W[m]=1
    print('nevyplněno',(W==0).sum(),time.time()-T0);np.save('ground.npy',A.clip(0,255).astype(np.uint8));np.save('groundbad.npy',bad)
elif KROK=='tridy':
    # třídy povrchu 2 m/px z ortofota a DMP: 0 neznámo (pod budovou), 1 zpevněno, 2 zeleň, 3 světlá půda / štěrk / pole
    import json,numpy as np
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    D=json.load(open(HERE+'/zlin.json'));T=np.load(HERE+'/strechy.npy');G=(np.load('dmr2.npy')-224.4413).astype('f4')
    D['b']+=[[0,0,'',None,[[v/10 for v in o[0]]]] for o in json.load(open(HERE+'/zlin_domy.json'))['n']]   # i doplněné stavby
    BM=Image.new('L',(3750,5000));d=ImageDraw.Draw(BM)
    for q,b in enumerate(D['b']):
        if q>=14730 or T[q,1]>>4!=7:d.polygon([((b[4][0][k]+3500)/2,(b[4][0][k+1]+6800)/2) for k in range(0,len(b[4][0]),2)],fill=1)
    BM=nd.binary_dilation(np.asarray(BM).astype(bool),iterations=1)
    O=np.zeros((5000,3750,3),'f4');H=np.zeros((5000,3750),'f4')
    for j in range(8):
        for i in range(6):
            O[j*625:(j+1)*625,i*625:(i+1)*625]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((625,625),Image.BOX))
            t=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100;H[j*625:(j+1)*625,i*625:(i+1)*625]=np.median(t.reshape(625,2,625,2).transpose(0,2,1,3).reshape(625,625,4),-1)
    H-=G;r,g,b=O[...,0],O[...,1],O[...,2];s=r+g+b;ex=2*g-r-b
    dark=(s<175)&(g<b+5);tree=(H>1.6)&(ex>2)|(H>3)
    gr=np.where(dark,g>=b-3,(ex>9)|((ex>4)&(s<230))).astype('f4');br=((r-b>26)&(ex<=9)&(s>250)&~tree).astype('f4')
    gr[tree]=1;w=np.where(BM,0,np.where(tree,.22,np.where(dark,.6,1))).astype('f4')
    c=np.zeros(r.shape,np.uint8);done=np.zeros(r.shape,bool)
    for q in(.8,1.8,4,10):
        dn=nd.gaussian_filter(w,q,truncate=3);k=(~done)&(dn>(.15 if q<10 else .02));pg=nd.gaussian_filter(gr*w,q,truncate=3)/np.maximum(dn,1e-6);pb=nd.gaussian_filter(br*w,q,truncate=3)/np.maximum(dn,1e-6)
        c[k]=np.where(pg>=.5,2,np.where(pb>.5,3,1))[k];done|=k
    # drobné ostrůvky (auta, šum) pryč
    for v in(1,2,3):
        l,n=nd.label(c==v);z=np.bincount(l.ravel());m=(z<12)[l]&(l>0);u=nd.generic_filter if 0 else None
        c[m]=nd.median_filter(c,7)[m]
    np.save('gcl.npy',c);print({k:round(100*float((c==k).mean()),1) for k in range(4)})
    P=np.array([[0,0,0],[150,148,146],[90,140,60],[190,165,125]],np.uint8)
elif KROK=='odstiny':
    # paleta povrchu: 1 zpevněno, 2–3 půda, 4–9 odstíny zeleně podle ortofota (průměr po ~14 m, pole a louky mají skutečné hranice)
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    c=np.load('gcl.npy');A=np.load('ground.npy').astype('f4');bad=np.load('groundbad.npy');w=(~bad&(c==2)).astype('f4')
    S=np.zeros_like(A);d=np.zeros(c.shape,bool)
    for q in(2.5,8,30,120):
        k=nd.gaussian_filter(w,q,truncate=2.5);m=~d&(k>.12 if q<120 else k>=0);S[m]=(np.stack([nd.gaussian_filter(A[...,z]*w,q,truncate=2.5) for z in range(3)],-1)/np.maximum(k,1e-6)[...,None])[m];d|=m
    v=S[(c==2)&~bad][::97];rng=np.random.default_rng(1);C=v[rng.choice(len(v),6,replace=False)]
    for _ in range(25):
        l=((v[:,None]-C[None])**2).sum(-1).argmin(1);C=np.array([v[l==k].mean(0) if (l==k).any() else C[k] for k in range(6)])
    C=C[np.argsort(C.sum(1))];print(np.round(C),np.bincount(l))
    o=np.zeros(c.shape,np.uint8)
    for z in range(0,5000,500):
        s=S[z:z+500];o[z:z+500]=4+((s[:,:,None]-C[None,None])**2).sum(-1).argmin(-1)
    o=nd.median_filter(o,7);o[c==1]=1;br=A.sum(-1);o[c==3]=np.where(nd.median_filter(br,5)[c==3]>430,3,2)
    np.save('gidx.npy',o)
elif KROK=='povrch':
    # výsledný povrch: gidx + ploty zeleně z OSM + lesní půda -> zlin_povrch.png (barvy modelu v paletě)
    import json,numpy as np,os,sys
    from PIL import Image,ImageDraw
    from scipy import ndimage as nd
    D=json.load(open(HERE+'/zlin.json'));o=np.load('gidx.npy').copy();G=(np.load('dmr2.npy')-224.4413).astype('f4')
    H=np.zeros((5000,3750),'f4')
    for j in range(8):
        for i in range(6):
            t=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100;H[j*625:(j+1)*625,i*625:(i+1)*625]=np.median(t.reshape(625,2,625,2).transpose(0,2,1,3).reshape(625,625,4),-1)
    H-=G
    g0=nd.median_filter(np.where(o<4,6,o),5)                # odstín zeleně i pod zpevněnou plochou
    gr=nd.distance_transform_edt(o<4,return_distances=False,return_indices=True);g0=np.where(o>=4,o,o[gr[0],gr[1]])
    k=np.where(o>=4,0,o)
    # tmavé plochy = stín nebo voda, ne asfalt: u řek a rybníků (do 14 m) a mimo zástavbu (budova dál než 70 m) zeleň
    S=np.zeros((5000,3750),'f4')
    for j in range(8):
        for i in range(6):S[j*625:(j+1)*625,i*625:(i+1)*625]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((625,625),Image.BOX)).astype('f4').sum(2)
    S=nd.median_filter(S,3);px=lambda r:[((r[j]+3500)/2,(r[j+1]+6800)/2) for j in range(0,len(r),2)]
    W=Image.new('L',(3750,5000));d=ImageDraw.Draw(W);B=Image.new('L',(3750,5000));e=ImageDraw.Draw(B)
    for r in D['w']:d.polygon(px(r[0]),fill=1)
    for l in D['wl']:
        if not l[3]if len(l)>3 else 1:d.line(px(l[2]),fill=1,width=max(1,int(l[1]/2)) if l[0]=='river' else 1)
    for b in D['b']:e.polygon(px(b[4][0]),fill=1)
    dw=nd.distance_transform_edt(np.asarray(W)==0)*2;db=nd.distance_transform_edt(np.asarray(B)==0)*2
    m=(k==1)&((dw<14)&(S<300)|(db>70)&(S<330));print('stíny a voda',m.sum());k[m]=0
    k=nd.median_filter(k,3)
    for v in(1,2,3):                                         # skvrny pod 80 m2 = auta, přístřešky, šum
        l,n=nd.label(k==v);z=np.bincount(l.ravel());k[(z<20)[l]&(l>0)]=0
    l,n=nd.label(k==0);z=np.bincount(l.ravel());m=(z<9)[l]&(l>0);k[m]=1
    nf=0
    for c,*q in D['g']:                                      # trávníky z mapy: kde je zeleně většina, celé zelené (cestičky mají vlastní síť)
        if c not in('grass','village_green','flowerbed','garden'):continue
        r=q[0];X=[(a+3500)/2 for a in r[0][::2]];Z=[(a+6800)/2 for a in r[0][1::2]];x0,x1,z0,z1=int(min(X))-1,int(max(X))+2,int(min(Z))-1,int(max(Z))+2
        if x0<0 or z0<0 or x1>3750 or z1>5000:continue
        im=Image.new('L',(x1-x0,z1-z0));d=ImageDraw.Draw(im)
        for t,p in enumerate(r):
            if len(p)>=6:d.polygon([((p[j]+3500)/2-x0-.5,(p[j+1]+6800)/2-z0-.5) for j in range(0,len(p),2)],fill=0 if t else 1)
        m=np.asarray(im)>0;s=k[z0:z1,x0:x1]
        if m.sum()and (s[m]==0).mean()>.6:s[m]=0;nf+=1
    # D49: na ortofotu ještě stavba – svahy a střední pás jsou dnes zatravněné (do 48 m od osy, pole dál zůstává)
    A=Image.new('L',(3750,5000));d=ImageDraw.Draw(A)
    for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_79.json')):
        if (a.get('silnice') or '').startswith('D49 '):
            for r in g:d.line(px(r),fill=1,width=2)
    k[nd.distance_transform_edt(np.asarray(A)==0)*2<48]=0
    f=np.where(k==0,g0,k)
    tr=(H>4)&(np.load('gcl.npy')==2);dn=nd.uniform_filter(tr.astype('f4'),13);fl=(dn>.72)&(k==0)
    l,n=nd.label(fl);z=np.bincount(l.ravel());fl&=(z>700)[l];f[fl]=10
    print('trávníky',nf,{v:round(100*float((f==v).mean()),1) for v in range(11)})
    P=[(0,0,0),(114,112,107),(113,97,77),(145,128,103),(86,120,62),(98,135,67),(110,148,74),(124,158,83),(136,168,92),(149,182,100),(66,92,48)]
    im=Image.fromarray(f.astype(np.uint8),'P');im.putpalette([a for p in P for a in p]+[0]*(768-33));im.save(HERE+'/zlin_povrch.png',optimize=True,bits=4);print(os.path.getsize(HERE+'/zlin_povrch.png'))
elif KROK=='lesy':
    # lesy: výška porostu z DMP − DMR a tmavost korun z ortofota po 10 m -> zlin_lesy.png (šedá: výška/2 m v horních 5 bitech, tón 0–7 v dolních 3)
    import numpy as np,os
    from PIL import Image
    from scipy import ndimage as nd
    G=(np.load('dmr2.npy')-224.4413).astype('f4');f=np.asarray(Image.open(HERE+'/zlin_povrch.png'));B=np.load('groundbad.npy')
    H=np.zeros((5000,3750),'f4');O=np.zeros((5000,3750,3),'f4')
    for j in range(8):
        for i in range(6):
            t=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100;H[j*625:(j+1)*625,i*625:(i+1)*625]=t.reshape(625,2,625,2).max((1,3))
            O[j*625:(j+1)*625,i*625:(i+1)*625]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((625,625),Image.BOX))
    H-=G;W=(f==10)&(H>3)
    # souvislý porost: otevření 14 m (řady stromů a parky pryč), plocha nad 2 ha
    o=nd.uniform_filter((f==10).astype('f4'),7)>.55;o=nd.binary_opening(o,iterations=8);l,n=nd.label(o);z=np.bincount(l.ravel());o&=(z>5000)[l];o=nd.binary_dilation(o,iterations=4)&(nd.uniform_filter((H>3.5).astype('f4'),5)>.5)
    c=lambda a:a.reshape(1000,5,750,5)
    fr=c(o.astype('f4')).mean((1,3));h=np.percentile(c(np.where(H>45,20,H)).transpose(0,2,1,3).reshape(1000,750,25),75,axis=-1)
    s=nd.median_filter(O.sum(2),3);lit=np.percentile(c(s).transpose(0,2,1,3).reshape(1000,750,25),70,axis=-1);lit=nd.gaussian_filter(lit,.7)
    m=(fr>.45)&(h>3);q=np.quantile(lit[m],np.arange(1,8)/8);t=np.digitize(lit,q);hq=np.clip(np.round(nd.median_filter(h,3)/2),1,31)
    v=np.where(m,hq*8+t,0).astype(np.uint8);Image.fromarray(v).save(HERE+'/zlin_lesy.png',optimize=True);print(os.path.getsize(HERE+'/zlin_lesy.png'),'les %.1f km2'%(m.sum()/1e4),'výška',np.percentile(h[m],[10,50,90]),q)
