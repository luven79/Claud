"""Stavby a ulice, které v mapovém podkladu chyběly, domy s přístavky a budovy s různě vysokými částmi (data ČÚZK, CC BY 4.0).
Použití: python3 build_domy.py stahni | deleni | nalezy | obrysy | strechy | barvy | casti | stavajici | zapis | ulice | mosty   (v tomto pořadí, aktuální složka;
předtím build_vysky.py stahni+mozaika, build_strechy.py stahni+tvary+tabulka, build_stromy.py ortofoto; potom build_stromy.py hledej…, build_povrch.py a build_vysky.py png)
stahni    = RÚIAN (půdorysy, ulice) a ZABAGED (budovy, silnice, cesty) -> ./cuzkv
deleni    = budovy s více výškami -> split.json (konstanta VYS v index.html; bl.json = {id:[styl,výška,terén,podlaží]} vypsaný z modelu)
nalezy    = stavby vidět jen v laseru -> domy2.json;  obrysy = půdorysy z registru + nálezy, které v modelu nejsou -> domy3.json, domy2D.json
strechy, barvy = tvar, výška a barva střech -> str2.json, roofc2.npy;  casti = dům a přístavky zvlášť -> casti.json, casti0.json
stavajici = části pro domy, které v modelu už jsou -> casti_st.json;  zapis = zlin_domy.json;  ulice = zlin_ulice.json
mosty     = mosty a lávky ze ZABAGED, výšky po 2 m a šířky z DMP, osy D49 -> mostz.json, zlin_mosty.json (potom build_vysky.py dalnice, proloz, vyrez, png)"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));KROK=sys.argv[1]
if KROK=='stahni':
    # RÚIAN a ZABAGED (ČÚZK, CC BY 4.0) pro výřez modelu -> cuzkv/{sluzba}_{vrstva}.json: [[atributy, [obrys/linie v metrech modelu,…]],…]
    import json,subprocess,sys,time,math,os,urllib.parse
    LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540
    B='https://ags.cuzk.gov.cz/arcgis/rest/services/'
    def ask(s,l,x0,z0,x1,z1,off=0):
        q=dict(f='json',where='1=1',geometry=f'{LON0+x0/KX},{LAT0-z1/KY},{LON0+x1/KX},{LAT0-z0/KY}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',geometryPrecision=7,resultOffset=off)
        for t in range(4):
            r=subprocess.run(['curl','-s','-m','90',B+s+f'/MapServer/{l}/query','--data',urllib.parse.urlencode(q)],capture_output=True,text=True).stdout
            try:
                j=json.loads(r)
                if 'features' in j:return j
            except ValueError:pass
            print('znovu',s,l,r[:120]);time.sleep(3*(t+1))
        raise SystemExit('nejde')
    def vrstva(s,l,n):
        f=f'cuzkv/{s}_{l}.json'
        if os.path.exists(f):return
        R={}
        for a in range(n):
            for b in range(n):
                x0,x1=-3500+7500*a/n,-3500+7500*(a+1)/n;z0,z1=-6800+10000*b/n,-6800+10000*(b+1)/n;off=0
                while 1:
                    j=ask(s,l,x0,z0,x1,z1,off)
                    for e in j['features']:
                        A={k.lower():v for k,v in e['attributes'].items() if v is not None};g=e.get('geometry')or{};G=g.get('rings')or g.get('paths')or([[ [g['x'],g['y']] ]] if 'x' in g else [])
                        R[A.get('objectid',len(R))]=[A,[[round(c,2) for p in r for c in((p[0]-LON0)*KX,(LAT0-p[1])*KY)] for r in G]]
                    if not j.get('exceededTransferLimit'):break
                    off+=len(j['features'])
                time.sleep(.3)
        json.dump(list(R.values()),open(f,'w'),ensure_ascii=False);print(s,l,len(R),flush=True)
    os.makedirs('cuzkv',exist_ok=True)
    for s,l,n in[('RUIAN',3,6),('RUIAN',4,1)]+[('ZABAGED_POLOHOPIS',l,n) for l,n in((99,3),(105,1),(84,2),(79,1),(80,1),(83,2),(82,1),(73,1),(67,1),(77,1),(75,1),(76,1))]:vrstva(s,l,n)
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
        if q in(1401,2931,2932):continue      # hotové ručně podle fotek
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
if KROK=='nalezy':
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
if KROK=='obrysy':
    # oficiální půdorysy (RÚIAN, ZABAGED), které v modelu chybí + nálezy z laseru, které v registru nejsou -> domy3.json [[obrys,…díry], druh, zdroj, plocha, čp, podlaží]
    import json,numpy as np,collections
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    D=json.load(open(HERE+'/zlin.json'));B0=json.load(open('domy2.json'));T0=np.load(HERE+'/strechy.npy')
    def pg(g):
        try:P=Polygon(np.array(g[0]).reshape(-1,2),[np.array(q).reshape(-1,2) for q in g[1:] if len(q)>=8]).buffer(0)
        except Exception:return None
        if P.geom_type!='Polygon':P=max(P.geoms,key=lambda x:x.area,default=None)
        return P if P is not None and P.area>0 else None
    L=[];
    def cekej(P,lim,co):
        T=STRtree(co);return T
    BP=[p for p in(pg(b[4]) for b in D['b']) if p is not None];ma=list(BP);out=[];C=collections.Counter()
    VY={18:0,7:1,3:1,8:1,2:1,6:3,1:2,12:2,13:2,16:2,17:2,10:2,4:2,5:4,14:4,15:4,11:4,9:4,20:4,21:2}
    def kolo(kand,lim,zdr):
        global ma
        T=STRtree(ma);nove=[]
        kand.sort(key=lambda k:-k[0].area)
        for P,kd,cp,fl in kand:
            s=0
            for i in T.query(P):
                s+=ma[i].intersection(P).area
                if s>lim*P.area:break
            if s>lim*P.area:C[zdr+' už je']+=1;continue
            nove.append((P,kd,cp,fl))
        T=STRtree([n[0] for n in nove]);pry=set()          # překryvy uvnitř jedné vrstvy: zůstane větší
        for q,n in enumerate(nove):
            for i in T.query(n[0]):
                if i!=q and i not in pry and q not in pry and nove[i][0].intersection(n[0]).area>.3*min(n[0].area,nove[i][0].area):pry.add(max(q,i))
        for q,(P,kd,cp,fl) in enumerate(nove):
            if q in pry:C[zdr+' dvojí']+=1;continue
            S=P.simplify(.12);S=S if S.is_valid and S.geom_type=='Polygon' else P
            rg=[np.round(np.array(r.coords)[:-1],1).ravel().tolist() for r in [S.exterior,*[h for h in S.interiors if Polygon(h).area>6]]]
            out.append([rg,kd,zdr,round(P.area,1),cp,fl]);ma.append(P);C[zdr]+=1
    R=json.load(open('cuzkv/RUIAN_3.json'));k=[]
    for a,g in R:
        if not g:continue
        P=pg(g);v=a.get('zpusobvyuzitikod')
        if P is None or P.area<9 or not(-3480<P.centroid.x<3980 and -6780<P.centroid.y<3180):continue
        kd=VY.get(v,-1)
        if kd<0:kd=0 if P.area<70 else 2 if P.area>300 else 1 if a.get('cisladomovni') and a.get('typstavebnihoobjektukod')==1 else 0
        k.append((P,kd,a.get('cisladomovni','') if a.get('typstavebnihoobjektukod')==1 else '',a.get('pocetpodlazi') or 0))
    kolo(k,.15,'R')
    for l,mn in((99,14),(105,14)):
        k=[]
        for a,g in json.load(open(f'cuzkv/ZABAGED_POLOHOPIS_{l}.json')):
            P=pg(g) if g else None
            if P is None or P.area<mn or not(-3480<P.centroid.x<3980 and -6780<P.centroid.y<3180):continue
            k.append((P,0 if P.area<75 else 1 if P.area<220 and l==99 else 2,'',0))
        kolo(k,.15,'Z'+str(l))
    from shapely.geometry import LineString      # nálezy z laseru nesmějí být mosty, nadjezdy ani jeřáby nad silnicí
    ln=lambda r:LineString(np.array(r).reshape(-1,2));Q=lambda l:[r for a,g in json.load(open(f'cuzkv/ZABAGED_POLOHOPIS_{l}.json')) for r in g if len(r)>=4]
    ZK=[ln(r).buffer(9) for l in(73,67,77) for r in Q(l)]+[ln(r).buffer(1.5) for l in(84,79,80,82,75,76) for r in Q(l)]+[ln(r[3]).buffer(1.5) for r in D['r'] if len(r[3])>=4]+[p for p in(pg(w) for w in D['w']) if p is not None];TZ=STRtree(ZK)
    DAL=[ln(r).buffer(130) for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_79.json')) for r in g if (a.get('silnice') or '').startswith('D49 ')]   # staveniště D49: hromady a buňky nejsou domy
    k=[]
    for r,kd,h,A in B0:
        if A<80:continue
        if any(q.intersects(ln(r)) for q in DAL):C['L staveniště']+=1;continue
        P=pg([r])
        if P is not None and any(ZK[i].intersection(P).area>4 for i in TZ.query(P)):C['L most/silnice']+=1;continue
        if P is not None:k.append((P,{'garage':0,'dum':1,'hala':2,'blok':3}[kd],'',0))
    kolo(k,.08,'L')
    json.dump(out,open('domy3.json','w'));json.dump({'b':[[0,0,'',None,o[0],0,0] for o in out]},open('domy2D.json','w'));print(len(out),C,collections.Counter((o[2],o[1]) for o in out))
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
    np.save('roofc2.npy',T);print(n);
if KROK=='casti':
    # dům s přístavkem / nepravidelný půdorys: rozdělit na 2–4 obdélné části, každá s vlastní střechou (plochá, sedlo, valba) podle laseru
    # vstup domy2D.json + str2.json -> casti.json {id:[[obrys,t,okap,sklon,zbytek],…]}
    import json,math,sys,numpy as np
    from PIL import Image,ImageDraw
    from shapely.geometry import Polygon,box
    from shapely import affinity
    for VST,STR,VYS in((HERE+'/zlin.json','str.json','casti0.json'),('domy2D.json','str2.json','casti.json')):
        D=json.load(open(VST));R=json.load(open(STR));N=1250;S=np.empty((8*N,6*N),np.int16)
        for j in range(8):
            for i in range(6):S[j*N:(j+1)*N,i*N:(i+1)*N]=np.load(f'dsm/{i}_{j}.npy')
        def lin(f,v):
            c=(v.mean(),0.) if f is None else None;k=np.ones(len(v),bool)
            for _ in range(3):
                a=v[k]
                if f is None:c=(float(np.median(a)),0.)
                else:
                    b=f[k];m=b.mean();q=((b-m)**2).sum();s=((b-m)*(a-a.mean())).sum()/q if q>1e-6 else 0;c=(a.mean()-s*m,s)
                r=np.abs(v-c[0]-(0 if f is None else c[1]*f));k=r<=np.partition(r,int(.82*(len(r)-1)))[int(.82*(len(r)-1))]+1e-9
            return c,float((r[k]**2).mean())
        def strecha(p,w,v,x0,x1,y0,y1):       # nejlepší střecha obdélníku; vrací t(1–4), okap, sklon, čtverec zbytku
            la,lb=x1-x0,y1-y0;P=p-(x0+x1)/2;W=w-(y0+y1)/2
            if la<lb:P,W,la,lb=W,P,lb,la
            c,e=lin(None,v);b=(1,c[0],0,e)
            if len(v)>=18 and lb>4:
                for t,f,Q in((2,1-2*np.abs(W)/lb,lb),(3,1-2*np.abs(P)/la,la),(4,np.minimum(lb/2-np.abs(W),la/2-np.abs(P))/(lb/2),lb)):
                    c,e2=lin(f,v)
                    if .09*Q<c[1]<.75*Q and e2<b[3]*((.7 if c[1]>1.3 else .55) if b[0]==1 else .86):b=(t,c[0],c[1]/Q,e2)
            return b
        def casti(P,p,w,v,hl=0):
            x0,y0,x1,y1=P.bounds;fill=P.area/((x1-x0)*(y1-y0)+1e-9);b=strecha(p,w,v,x0,x1,y0,y1)
            if b[0]>1 and fill<.78:
                c,e=lin(None,v);b=(1,c[0],0,e)
            ja=[(P,)+b];E=b[3]*len(v)
            if hl>=2 or len(v)<34 or b[3]<.09:return ja,E
            best=None
            for ax,(a0,a1,q) in enumerate(((x0,x1,p),(y0,y1,w))):
                for c in np.arange(a0+3,a1-2.99,1.):
                    A=q<c;n=A.sum()
                    if n<11 or len(v)-n<11:continue
                    Pa=P.intersection(box(x0-1,y0-1,c,y1+1) if ax==0 else box(x0-1,y0-1,x1+1,c));Pb=P.difference(Pa)
                    if Pa.geom_type!='Polygon' or Pb.geom_type!='Polygon' or Pa.area<9 or Pb.area<9 or Pa.buffer(-1.3).is_empty or Pb.buffer(-1.3).is_empty:continue
                    s=0;fl=0
                    for Q,k in((Pa,A),(Pb,~A)):
                        X0,Y0,X1,Y1=Q.bounds;r=strecha(p[k],w[k],v[k],X0,X1,Y0,Y1);fq=Q.area/((X1-X0)*(Y1-Y0));s+=r[3]*k.sum()*(1.25 if fq<.8 else 1)
                    if best is None or s<best[0]:best=(s,Pa,Pb,A)
            if best is None or best[0]>E*.86:return ja,E
            _,Pa,Pb,A=best;ca,ea=casti(Pa,p[A],w[A],v[A],hl+1);cb,eb=casti(Pb,p[~A],w[~A],v[~A],hl+1)
            if ea+eb>E*(.66 if hl==0 else .7):return ja,E
            return ca+cb,ea+eb
        out={};n=0;ids=[q for q in R if R[q][3]>.33 and R[q][5]>=34 and R[q][0]!=7]
        for q in ids:
            g=D['b'][int(q)][4]
            if len(g)>1:continue
            P=Polygon(np.array(g[0]).reshape(-1,2))
            if not P.is_valid or P.area>2500:continue
            X0,Z0,X1,Z1=[int(math.floor(t)) for t in P.bounds];X1+=1;Z1+=1;K=2;im=Image.new('L',((X1-X0)*K,(Z1-Z0)*K));ImageDraw.Draw(im).polygon([((x-X0)*K,(z-Z0)*K) for x,z in list(P.buffer(-.45).exterior.coords) ] if P.buffer(-.45).geom_type=='Polygon' and not P.buffer(-.45).is_empty else [((x-X0)*K,(z-Z0)*K) for x,z in P.exterior.coords],fill=1)
            m=np.asarray(im).reshape(Z1-Z0,K,X1-X0,K).sum((1,3))>=3;iz,ix=np.nonzero(m)
            if len(iz)<34:continue
            v=S[iz+Z0+6800,ix+X0+3500]/100.
            if (v<-250).any():continue
            a=np.array(P.exterior.coords);d=np.diff(a,axis=0);L=np.hypot(d[:,0],d[:,1]);an=np.arctan2(d[:,1],d[:,0]);u=np.angle((L*np.exp(4j*an)).sum())/4   # převládající směr stěn
            co,si=math.cos(u),math.sin(u);rt=lambda x,z:(x*co+z*si,-x*si+z*co);Q=Polygon([rt(x,z) for x,z in P.exterior.coords]);p,w=rt(ix+X0+.5,iz+Z0+.5)
            c,E=casti(Q,p,w,v)
            if len(c)==1 and c[0][1]==1:continue
            if len(c)==1 and R[q][0]>1:continue
            L=[]
            for Pq,t,y,k,e in c:
                s=Pq.simplify(.1);cc=np.array(s.exterior.coords)[:-1];L.append([np.round(np.stack([cc[:,0]*co-cc[:,1]*si,cc[:,0]*si+cc[:,1]*co],1),2).ravel().tolist(),t,round(y,2),round(k,3),round(e**.5,2)])
            out[q]=L;n+=1
        json.dump(out,open(VYS,'w'));import collections;print(len(ids),'řešeno',n,'části',collections.Counter(len(l) for l in out.values()),collections.Counter(x[1] for l in out.values() for x in l),'zbytek',np.quantile([x[4] for l in out.values() for x in l],[.5,.75,.9]))
if KROK=='stavajici':
    import json,re,numpy as np
    J=open(HERE+'/index.html').read();V=re.sub(r'const VYS=\[.*?\];','',J,flags=re.S);bl=json.load(open('bl.json'));K=json.load(open('casti0.json'));D=json.load(open(HERE+'/zlin.json'))['b'];T=np.load(HERE+'/strechy.npy')
    G=(np.load('dmr2.npy')-224.4413).astype('f4');ids=set(map(int,re.findall(r'(?<![\d.\-#\w])\d{3,5}(?![\d.\w])',V)))|{x[0] for x in json.load(open('split.json'))};out={};n=[0,0,0]
    for q,L in K.items():
        b=D[int(q)];o=b[4][0]
        if bl.get(q,['?'])[0]!='house' or T[int(q),1]>>4==7 or o[1]<-4600 and o[0]<-2400:n[0]+=1;continue
        if int(q) in ids:n[1]+=1;continue
        P=[]
        for r,t,y,k,e in L:
            g=float(np.median([G[min(4999,max(0,int((z+6800)/2))),min(3749,max(0,int((x+3500)/2)))] for x,z in zip(r[::2],r[1::2])]))
            if y-g>1.7 and y-g<40:P.append([[int(round(v*10)) for v in r],t,int(round(y*10)),round(k,2)])
        if len(P)<1 or len(P)<len(L) and len(P)<2:n[2]+=1;continue
        P.sort(key=lambda p:-abs(sum(p[0][k]*p[0][(k+3)%len(p[0])]-p[0][(k+2)%len(p[0])]*p[0][k+1] for k in range(0,len(p[0]),2))));out[q]=P
    print(len(out),'vynecháno (jiný typ, ručně, nízké)',n);json.dump(out,open('casti_st.json','w'))
if KROK=='zapis':
    # domy3.json + střechy + části + barvy -> zlin_domy.json: [[obrys v dm], druh 0 garáž 1 dům 2 hala 3 blok 4 veřejná, střecha 1 plochá 2 sedlo 3 sedlo napříč 4 valba 5 křídla, výška okapu v dm nad náměstím Míru, sklon, barva, díry?]
    import collections
    from shapely.geometry import Point
    from shapely.strtree import STRtree
    B=json.load(open('domy3.json'));R=json.load(open('str2.json'));K=json.load(open('casti.json'));C=np.load('roofc2.npy');G=(np.load('dmr2.npy')-224.4413).astype('f4');out=[];sk=collections.Counter();nsp=0
    PK=[Polygon(np.array(r).reshape(-1,2)).buffer(0) for r in D['pk'] if len(r)>=6];TK=STRtree(PK)
    def stred(r):return sum(r[::2])/len(r)*2,sum(r[1::2])/len(r)*2
    def vozidla(r,kd,z):   # zaparkované autobusy a kamiony
        if z!='L' or kd>1:return False
        P=Polygon(np.array(r).reshape(-1,2));c=P.centroid
        return 1895<c.x<2010 and -235<c.y<-40 and P.area<400 or P.area<160 and any(PK[i].contains(c) for i in TK.query(c))
    def rucne(r,z):   # centrum a Racková jsou hotové podle fotek: tam jen budovy z registru
        x,y=stred(r)
        return z in('L','Z105') and (-900<x<450 and -650<y<650 or x<-2400 and y<-4600)
    from shapely.geometry import LineString
    AU=[LineString(np.array(r[3]).reshape(-1,2)) for r in D['r'] if r[0] in('primary','secondary','tertiary','residential','unclassified','service') and len(r[3])>=4];TA=STRtree(AU);VO=[Polygon(np.array(w[0]).reshape(-1,2)).buffer(0) for w in D['w']];TV=STRtree(VO)
    def nasilnici(r):
        P=Polygon(np.array(r).reshape(-1,2)).buffer(0)
        return any(AU[i].intersection(P).length>4.5 for i in TA.query(P)) or any(VO[i].intersection(P).area>15 for i in TV.query(P))
    def g0(x,z):return G[min(4999,max(0,int((z+6800)/2))),min(3749,max(0,int((x+3500)/2)))]
    def add(r,kd,t,y,k,col,h=()):
        global out
        g=float(np.median([g0(x,z) for x,z in zip(r[::2],r[1::2])]))
        if not 1.7<y-g<60:sk['výška']+=1;return
        if kd==3 and y-g<5:kd=1
        if kd==0 and y-g>5.5:kd=1 if abs(area(r))<220 else 2
        e=[[int(round(v*10)) for v in r],kd,t,int(round(y*10)),round(k,2),''.join('%02x'%int(v) for v in col) if col.sum() else '']
        if h:e.append([[int(round(v*10)) for v in q] for q in h])
        out.append(e)
    def area(r):n=len(r);return sum(r[k]*r[(k+3)%n]-r[(k+2)%n]*r[k+1] for k in range(0,n,2))/2
    for q,(rg,kd,z,A,cp,fl) in enumerate(B):
        r=rg[0];f=R.get(str(q))
        if not f:sk['bez střechy']+=1;continue
        if rucne(r,z):sk['ručně hotové']+=1;continue
        if nasilnici(r):sk['na silnici']+=1;continue
        if vozidla(r,kd,z):sk['vozidla']+=1;continue
        t,y,k,e=f[:4]
        if z=='L' and t==1 and e>1.2 and str(q) not in K:sk['nerovné']+=1;continue
        if str(q) in K:
            nsp+=1
            for s in K[str(q)]:add(s[0],kd,s[1],s[2],s[3],C[q])
            continue
        P=Polygon(np.array(r).reshape(-1,2))
        if kd>=2 and e>1. and P.is_valid and len(rg)==1:
            a=np.array(r).reshape(-1,2);d=np.roll(a,-1,0)-a;L=np.hypot(d[:,0],d[:,1]);X=pts(P);S2=cut(P,d[L.argmax()]/L.max(),3) if X else None
            if S2 and 2<=len(S2)<=8:
                nsp+=1
                for x in S2:add(np.array(x[0].simplify(.05).exterior.coords)[:-1].ravel().tolist(),kd,1,x[1],0,C[q])
                continue
        if t>1 and e>1.2:t,k=1,0
        add(r,kd,t,y,k,C[q],rg[1:])
    json.dump({'n':out,'c':json.load(open('casti_st.json'))},open(HERE+'/zlin_domy.json','w'),separators=(',',':'));import os
    print(len(out),'děleno',nsp,sk,os.path.getsize(HERE+'/zlin_domy.json'),collections.Counter((o[1],o[2]) for o in out))
    N=['garage','dum','hala','blok','blok'];json.dump([[[v/10 for v in b[0]],N[b[1]]] for b in out],open('dv.json','w'))
if KROK=='ulice':
    # ulice, silnice, cesty a chodníky, které v modelu chybí (ZABAGED ČÚZK), šířka ze snímku, jméno z RÚIAN -> zlin_ulice.json [[třída, šířka, jméno, čára, jednosměrka]]
    import json,math,numpy as np,collections,os
    from PIL import Image
    from shapely.geometry import LineString,Point,Polygon
    from shapely.strtree import STRtree
    Z=HERE+'/';D=json.load(open(Z+'zlin.json'));Q=lambda l:json.load(open(f'cuzkv/{l}.json'))
    CAR=re_car=('primary','secondary','tertiary','residential','unclassified','service','living_street','unknown','motorway','pedestrian')
    O=np.zeros((10000,7500,3),'u1')
    for j in range(8):
        for i in range(6):O[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.asarray(Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((1250,1250),Image.BOX))
    o=O.astype(int);PAV=((2*o[...,1]-o[...,0]-o[...,2]<10)&(o.sum(2)>200)&(o.max(2)-o.min(2)<48));del o
    def pv(x,z):
        i,j=int(x+3500),int(z+6800);return 0<=i<7500 and 0<=j<10000 and PAV[j,i]
    segs=[];sk=[]
    for r in D['r']:
        if r[0]=='rail':continue
        c=0 if r[0] in CAR else 1 if r[0]=='track' else 2
        for k in range(0,len(r[3])-3,2):segs.append((r[3][k:k+4],c,(r[1] or 3)/2))
    def strom():
        global SL,T
        SL=[LineString([s[0][:2],s[0][2:]]) for s in segs];T=STRtree(SL)
    strom()
    VX=np.array([p for s in segs if s[1]<2 for p in(s[0][:2],s[0][2:])]);from scipy.spatial import cKDTree
    KV=cKDTree(VX);VF=np.array([p for s in segs for p in(s[0][:2],s[0][2:])]);KF=cKDTree(VF)
    def mam(x,z,a,car):      # je tu už taková cesta?
        p=Point(x,z);R=8.5 if car else 5
        for i in T.query(p.buffer(R)):
            s,c,hw=segs[i];d=SL[i].distance(p)
            if d>(max(R-1.5,hw+1) if car and c<2 else R if c==2 or not car else 3):continue
            if car and c==2 and d>1.6:continue          # ulice přesně na stávající pěší cestě = pěší
            b=math.atan2(s[3]-s[1],s[2]-s[0]);t=abs((a-b+math.pi/2)%math.pi-math.pi/2)
            if t<.6 or d<1.2:return True
            if not car and d<hw+.5:return True
        return False
    F=[]
    def add(l,f):
        for a,g in Q('ZABAGED_POLOHOPIS_'+str(l)):
            k=f(a)
            if not k:continue
            for r in g:F.append((r,)+k+(l,))
    S={'S1':0}
    def f79(a):
        t=a['typsil_p'];ow=1 if a.get('dpr_smer_k') in(1,'1') or 'souhlasný' in a['dpr_smer_p'] else 0
        if 'dálnice' in t:return('primary',11,ow)
        if t.startswith('silnice I.'):return('primary',8 if ow else 12,ow)
        if t.startswith('silnice II.'):return('tertiary',7,ow)
        return('tertiary',6.5,ow)
    add(79,f79);add(80,lambda a:('unclassified',5,0));add(84,lambda a:None if a['typulice_k'] in('125',) else('residential',5,0) if a['typulice_k'] in('026','926') else('footway',2.2,0))
    def f83(a):
        t,p=a['typcesty_p'],a.get('povrch_p') or ''
        if 'parková' in t:return('footway',2.2,0) if 'asfalt' not in p else('footway',2.6,0)
        if 'neudrž' in t:return('track',3,0)
        return('service',4,0) if 'asfalt' in p or 'panel' in p else('track',3,0)
    add(83,f83);add(82,lambda a:('path',1.8,0) if 'neudrž' in a['typuskom_p'] else('footway',2,0))
    def sirka(l,c,w):
        if c in('footway','path','track'):return w
        W=[]
        for k in range(0,len(l)-3,2):
            ax,az,bx,bz=l[k:k+4];L=math.hypot(bx-ax,bz-az)
            if L<1:continue
            ux,uz=(bx-ax)/L,(bz-az)/L
            for s in np.arange(2,L,5):
                x,z=ax+ux*s,az+uz*s
                if not pv(x,z):continue
                h=[0,0]
                for q,sg in enumerate((1,-1)):
                    while h[q]<9 and pv(x-uz*sg*(h[q]+.5),z+ux*sg*(h[q]+.5)):h[q]+=.5
                W.append(h[0]+h[1])
        lo,hi={'primary':(7.5,14),'tertiary':(5.5,8),'residential':(4,6),'unclassified':(3.5,6),'service':(3,5),'motorway':(11,11)}[c]
        return round(min(hi,max(lo,np.quantile(W,.33) if len(W)>3 else w))*2)/2
    RU=[(LineString(np.array(r).reshape(-1,2)),a['nazev']) for a,g in Q('RUIAN_4') for r in g if len(r)>=4];TR=STRtree([r[0] for r in RU])
    def jmeno(l):
        c=collections.Counter()
        for t in(.2,.5,.8):
            p=LineString(np.array(l).reshape(-1,2)).interpolate(t,normalized=True);b=min(((RU[i][0].distance(p),RU[i][1]) for i in TR.query(p.buffer(9))),default=(99,''))
            if b[0]<8:c[b[1]]+=1
        return c.most_common(1)[0][0] if c and c.most_common(1)[0][1]>=2 else None
    out=[];pl=F[0][4];nz=0
    for r,c,w,ow,ly in F:
        if ly!=pl:          # další vrstva ZABAGED: neopakovat, co už přidala předchozí
            for u in out[nz:]:segs+=[(u[3][k:k+4],0 if u[0] in CAR else 1 if u[0]=='track' else 2,u[1]/2) for k in range(0,len(u[3])-3,2)]
            nz=len(out);pl=ly;strom()
        car=c not in('footway','path');P=[]
        for k in range(0,len(r)-3,2):          # převzorkovat po ≤6 m
            ax,az,bx,bz=r[k:k+4];L=math.hypot(bx-ax,bz-az);n=max(1,math.ceil(L/6));a=math.atan2(bz-az,bx-ax)
            for q in range(n):P.append((ax+(bx-ax)*q/n,az+(bz-az)*q/n,a,q==0))
        P.append((r[-2],r[-1],P[-1][2] if P else 0,True));run=[]
        ok=[-3460<x<3960 and -6760<z<3160 and not(-900<x<450 and -650<z<650 or x<-2400 and z<-4600) and not mam(x,z,a,car) for x,z,a,_ in P]   # centrum a Racková jsou hotové podle fotek
        k=0
        while k<len(P):
            if not ok[k]:k+=1;continue
            e=k
            while e+1<len(P) and ok[e+1]:e+=1
            a,b=max(0,k-1),min(len(P)-1,e+1);q=[(x,z) for t,(x,z,_,v) in enumerate(P[a:b+1]) if v or t in(0,b-a)];L=sum(math.hypot(q[t+1][0]-q[t][0],q[t+1][1]-q[t][1]) for t in range(len(q)-1))
            if L>(14 if car else 9) and len(q)>1:
                q=[list(p) for p in q]
                for t,on in((0,a<k or k==0),(-1,b>e or e==len(P)-1)):     # konce přichytit na stávající uzel
                    d,i=(KV if car else KF).query(q[t])
                    if 0<d<4.5:q[t]=[float(v) for v in(VX if car else VF)[i]]
                out.append([c,w,None,[round(v,1) for p in q for v in p],ow])
            k=e+1
    # spojit navazující úseky (uzel stupně 2, stejná třída a směr)
    def uz(l,e):return(round(l[0],1),round(l[1],1)) if e==0 else(round(l[-2],1),round(l[-1],1))
    ch=True
    while ch:
        ch=False;N=collections.defaultdict(list)
        for i,r in enumerate(out):
            if r:N[uz(r[3],0)].append((i,0));N[uz(r[3],1)].append((i,1))
        for u,v in N.items():
            if len(v)!=2 or v[0][0]==v[1][0]:continue
            (i,a),(j,b)=v
            if not out[i] or not out[j] or out[i][0]!=out[j][0] or out[i][4]!=out[j][4] or len(out[i][3])+len(out[j][3])>120:continue
            if uz(out[i][3],a)!=u or uz(out[j][3],b)!=u:continue
            rv=lambda l:[v for k in range(len(l)-2,-1,-2) for v in l[k:k+2]]
            if out[i][4] and a==b:continue
            A,B=(out[i][3],out[j][3]) if a==1 else(out[j][3],out[i][3]) if b==1 else(rv(out[i][3]),out[j][3])
            if a==1 and b==1:B=rv(B)
            out[i][3]=A+B[2:];out[j]=None;ch=True
    R=[]
    for r in out:
        if not r:continue
        r[1]=sirka(r[3],r[0],r[1]);r[2]=jmeno(r[3]) if r[0] in('residential','tertiary','primary','unclassified','service') else None;R.append(r if r[4] else r[:4])
    from shapely.ops import unary_union
    DA=unary_union([LineString(np.array(g).reshape(-1,2)).buffer(4) for a,q in Q('ZABAGED_POLOHOPIS_79') if (a.get('silnice') or '').startswith('D49 ') for g in q])   # D49 je v zlin_mosty.json jako dálnice
    R=[r for r in R if DA.intersection(LineString(np.array(r[3]).reshape(-1,2))).length<.6*LineString(np.array(r[3]).reshape(-1,2)).length]
    json.dump(R,open(Z+'zlin_ulice.json','w'),separators=(',',':'),ensure_ascii=False)
    C=collections.Counter();[C.update({r[0]:round(LineString(np.array(r[3]).reshape(-1,2)).length)}) for r in R];print(len(R),'délky m',dict(C),os.path.getsize(Z+'zlin_ulice.json'),collections.Counter((r[0],r[1]) for r in R if r[0] in('primary','tertiary','residential')).most_common(16));print(collections.Counter(r[2] for r in R).most_common(12))
if KROK=='mosty':
    import json,re,numpy as np,math,sys
    from shapely.geometry import LineString,Polygon,Point
    from shapely.ops import substring
    from scipy import ndimage as nd
    from PIL import Image,ImageDraw
    Z=HERE+'/';s=open(HERE+'/index.html').read();i=s.index('const BRIDGES=')+14;B=json.JSONDecoder().raw_decode(s[i:])[0]
    D=json.load(open(Z+'zlin.json'));U=json.load(open(Z+'zlin_ulice.json'));ls=lambda r:LineString(np.array(r).reshape(-1,2))
    BL=[ls(b[3]).buffer(9) for b in B]+[LineString([(1649.9,-261.9),(1658.7,-290.5)]).buffer(9),LineString([(2520.4,-35.1),(2539.2,-56.2)]).buffer(9)]
    RL=[(ls(r[3]),r,q) for q,r in enumerate(D['r']+U) if len(r[3])>=4]
    S=np.zeros((10000,7500),'f4')
    for j in range(8):
        for i in range(6):S[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100
    G=(np.load('dmr2.npy')-224.4413).astype('f4')
    sv=lambda P:nd.map_coordinates(S,[P[...,1]+6800-.5,P[...,0]+3500-.5],order=1,mode='nearest')
    gv=lambda P:nd.map_coordinates(G,[(P[...,1]+6800)/2-.5,(P[...,0]+3500)/2-.5],order=1,mode='nearest')
    CAR=('motorway','trunk','primary','secondary','tertiary','residential','unclassified','service','track','living_street','motorway_link','trunk_link','primary_link')
    out=[];sk=[]
    for l in(73,67):
        for a,g in json.load(open(f'cuzkv/ZABAGED_POLOHOPIS_{l}.json')):
            for r in g:
                if len(r)<4:continue
                L=ls(r);c=L.centroid;n=L.length
                if not(-3450<c.x<3950 and -6750<c.y<3150):continue
                if any(b.intersection(L).length>.4*n for b in BL):continue
                if -1400<c.x<450 and -400<c.y<650 and l==73 or(c.x<-2400 and c.y<-4600):sk.append((l,round(c.x),round(c.y),'ručně'));continue
                e0,e1=Point(L.coords[0]),Point(L.coords[-1]);b=None
                for p,rr,q in RL:
                    if p.distance(c)>14:continue
                    if l==73 and rr[0] not in CAR+('rail',):continue
                    if l==67 and rr[0] in CAR+('rail',) :continue
                    t0,t1=p.project(e0),p.project(e1);
                    if abs(t1-t0)<.55*n:continue
                    d=(p.interpolate(t0).distance(e0)+p.interpolate(t1).distance(e1)+p.distance(c))/3
                    if d>(12 if rr[0]=='motorway' else 5):continue
                    if b is None or d<b[0]:b=(d,p,rr,q,min(t0,t1),max(t0,t1))
                out.append(dict(l=l,c=(round(c.x),round(c.y)),n=n,L=[list(v) for v in L.coords],r=b and dict(d=round(b[0],1),cl=b[2][0],w=b[2][1],nm=b[2][2],q=b[3],L=[list(v) for v in substring(b[1],b[4],b[5]).coords])))
    json.dump(out,open('mostz.json','w'));print(sk)
    for q,o in enumerate(out):print(q,o['l'],o['c'],round(o['n']),o['r'] and {k:v for k,v in o['r'].items() if k!='L'})
    # mosty a lávky ze ZABAGED, které v modelu chybí: osa podle ulice, výška po 2 m a šířka z DMP -> zlin_mosty.json
    import json,numpy as np,math
    from shapely.geometry import LineString,Point
    from scipy import ndimage as nd
    O=json.load(open('mostz.json'));V=[];Lk=[]
    S=np.zeros((10000,7500),'f4')
    for j in range(8):
        for i in range(6):S[j*1250:(j+1)*1250,i*1250:(i+1)*1250]=np.load(f'dsm/{i}_{j}.npy').astype('f4')/100
    G=(np.load('dmr2.npy')-224.4413).astype('f4');S2=nd.minimum_filter(S,3)
    sv=lambda P,A=S:nd.map_coordinates(A,[P[...,1]+6800-.5,P[...,0]+3500-.5],order=1,mode='nearest')
    gv=lambda P:nd.map_coordinates(G,[(P[...,1]+6800)/2-.5,(P[...,0]+3500)/2-.5],order=1,mode='nearest')
    D49=[LineString(np.array(r).reshape(-1,2)) for a,g in json.load(open('cuzkv/ZABAGED_POLOHOPIS_79.json')) for r in g if (a.get('silnice') or '').startswith('D49 ')]
    NIV=np.load('d49_niveleta.npy')
    VYN={0:'v lese, bez cesty',28:'v lese, bez cesty',9:'propustek pod třídou T. Bati',2:'propustek',15:'propustek',14:'propustek',39:'propustek',27:'most Dlouhá hotový',25:'propustek trati',22:'železniční most',4:'propustek',5:'v terénu',44:'mimo cestu',24:'propustek'}
    def ext(L,a):           # osa prodloužená o a m na obě strany
        P=np.array(L.coords);u=P[0]-P[1];u/=np.hypot(*u);w=P[-1]-P[-2];w/=np.hypot(*w);return LineString(np.r_[[P[0]+u*a],P,[P[-1]+w*a]])
    RD={}
    import sys
    D=json.load(open(HERE+'/zlin.json'));U=json.load(open(HERE+'/zlin_ulice.json'));RR=D['r']+U
    for q,o in enumerate(O):
        if q in VYN:continue
        r=o['r'];ax=LineString(o['L']);mw=r and r['cl']=='motorway'
        if r and not mw and q!=6:ax=LineString(r['L'])
        if ax.length<1:ax=LineString(o['L'])
        n=ax.length;Z=30 if o['l']==73 else 0
        # pokračování osy po skutečné ulici (ne přímkou), kde to jde
        if r and not mw and Z:
            F=LineString(np.array(RR[r['q']][3]).reshape(-1,2));a,b=F.project(Point(ax.coords[0])),F.project(Point(ax.coords[-1]));rev=a>b
            def at(s):
                t=(a-s) if rev else (a+s)
                if 0<=t<=F.length:p=F.interpolate(t);return np.array([p.x,p.y])
                E=ext(F,60);p=E.interpolate(t+60);return np.array([p.x,p.y])
        else:
            E=ext(ax,40)
            def at(s,E=E):p=E.interpolate(s+40);return np.array([p.x,p.y])
        ss=np.arange(-Z,n+Z+.01,2) if Z else np.linspace(0,n,max(4,round(n/2))+1);P=np.array([at(s) for s in ss]);T=np.array([at(s+.5)-at(s-.5) for s in ss]);T/=np.hypot(*T.T)[:,None];N=np.c_[-T[:,1],T[:,0]]
        y=np.median(sv(P[:,None]+N[:,None]*np.array([-1,-.5,0,.5,1.])[None,:,None]),1);g=gv(P)
        on=(ss>=0)&(ss<=n)
        if mw:
            d=np.hypot(P[:,None,0]-NIV[None,:,0],P[:,None,1]-NIV[None,:,1]);y=NIV[d.argmin(1),2]
            V.append(dict(q=q,nm='D49',cl='motorway',w=10.75,sw=.9,L=ax,y=y,on=on));continue
        if o['l']==67:         # lávka: laser vodu pod roštem někdy nevidí -> parabola přes změřené body
            pe=lambda t:float(np.median(gv(np.array([at(t+e) for e in(-1,0,1)]))))
            if n<15:Y=np.interp(ss,[0,n],[pe(-1.5)+.12,pe(n+1.5)+.12]);Y=Y+.12*np.sin(np.pi*ss/n);a0,a1=0,n      # mostek pod stromy: rovně mezi břehy
            else:
                s1=np.arange(0,n+.01,1);P1=np.array([at(t) for t in s1]);T1=np.array([at(t+.5)-at(t-.5) for t in s1]);N1=np.c_[-T1[:,1],T1[:,0]]
                y1=sv(P1[:,None]+N1[:,None]*np.array([-.5,0,.5])[None,:,None]).max(1);g1=gv(P1);K=np.flatnonzero((y1>g1+.35));best=(0,None)
                for a in K:
                    for b in K[K>a+3]:
                        for m in K[K>b+3]:
                            c=np.polyfit(s1[[a,b,m]]/n,y1[[a,b,m]],2)
                            if not -12<c[0]<=.3:continue
                            v=np.polyval(c,s1/n);e=(abs(v-y1)<.17)&(y1>g1+.35);k=e.sum()-3*(v[[0,-1]]>g1[[0,-1]]+2.2).sum()
                            if k>best[0]:best=(k,np.polyfit(s1[e]/n,y1[e],2))
                c=best[1];a0,a1=0,n;f=lambda t:float(np.polyval(c,t/n))
                while a0>-9 and f(a0)>pe(a0)+.12:a0-=.5
                while a1<n+9 and f(a1)>pe(a1)+.12:a1+=.5
                t=np.linspace(a0,a1,round((a1-a0)/1.5)+1);Y=np.array([f(v) for v in t]);m=min(4,len(t)//3);b0,b1=Y[0]-pe(a0)-.03,Y[-1]-pe(a1)-.03;Y[:m]-=b0*(1-np.arange(m)/m)**1.5;Y[-m:]-=b1*(1-np.arange(m)[::-1]/m)**1.5;print('lávka',q,'shoda',best[0],'z',len(s1),'prodloužení',a0,round(a1-n,1),'konce',round(Y[0]-pe(a0),2),round(Y[-1]-pe(a1),2))
            ax=LineString([at(a0),at(a1)]) if n>=15 else ax;y=Y;g=Y;
            Lk.append(dict(q=q,L=ax,y=Y,z=(y-g).round(1)));continue
        raw=y.copy();ap=~on
        dk=np.where(on)[0]
        if n>=20 or q in(18,37,45,47,54,32,56,10):       # mostovka viditelná v laseru
            v=raw[dk];md=nd.median_filter(v,min(15,len(v)|1),mode='nearest');k=abs(v-md)<.6;v=np.interp(ss[dk],ss[dk][k],v[k]);y[dk]=nd.median_filter(v,3,mode='nearest')
        else:                                               # malý most pod stromy: rovně mezi břehy
            ya=np.median(g[(ss>=-5)&(ss<=-1)]);yb=np.median(g[(ss>=n+1)&(ss<=n+5)]);y[dk]=ya+(yb-ya)*ss[dk]/n+.08
        y[ap]=np.where((raw[ap]-g[ap]<1.8)&(raw[ap]>g[ap])&(n>=20),raw[ap],g[ap]);y[ap]=nd.median_filter(y,5,mode='nearest')[ap]
        for a,b,d in((dk[0],-1,-1),(dk[-1],len(y),1)):     # plynulé napojení předpolí
            for k in range(a+d,b,d):y[k]=np.clip(y[k],y[k-d]-.16,y[k-d]+.16)
        y=nd.gaussian_filter1d(y,.8,mode='nearest')
        # šířka mostovky: souvislý pás ±0,6 m kolem výšky v ose, nad dnem aspoň 1 m
        W=[]
        for k in np.flatnonzero(on):
            c=np.arange(-14,14.01,.5);v=sv(P[k]+N[k]*c[:,None]);m=28
            a=b=m
            while a>0 and abs(v[a-1]-y[k])<.9 :a-=1
            while b<56 and abs(v[b+1]-y[k])<.9:b+=1
            if min(v[max(0,a-5):a+1].min(),v[b:b+6].min())<y[k]-1.2 and v[max(0,a-5):a+1].min()<y[k]-.9 and v[b:b+6].min()<y[k]-.9:W.append((b-a)/2)
        wt=float(np.median(W)) if W else None;w=r['w'] if r else 4
        V.append(dict(q=q,nm=r['nm'],cl=r['cl'],w=w,wt=wt,L=ax,y=y,on=on,g=g))
    out={'b':[],'l':[]};rl=lambda L:[round(v,1) for p in L.coords for v in p]
    for v in V:
        if v['cl']!='motorway':
            wt=v['wt'];cl=v['cl'];w=v['w']
            if q==6:pass
            if wt:
                if wt>=w+2.4:sw=min(2.2,(wt-w)/2-.1) if wt-w<4.6 else 1.6;w=max(w,wt-2*sw)
                else:w=max(2.6,min(w,wt-.9));sw=max(.45,(wt-w)/2)
            else:sw=.5
            v['w'],v['sw']=round(w,1),round(sw,2)
        print(v['q'],v['nm'],v['cl'],'L',round(v['L'].length),'w',v['w'],'+',v['sw'],'laser šířka',v.get('wt'),'výška',[round(float(a),1) for a in v['y'][::3]],'nad dnem',round(float((v['y']-v['g'])[v['on']].max()),1) if 'g' in v else '')
        out['b'].append([v['nm'],v['cl'],v['w'],v['sw'],rl(v['L']),[round(float(a),2) for a in v['y']]])
    for l in Lk:
        print('L',l['q'],round(l['L'].length),l['y'].round(1).tolist(),l['z'].tolist());out['l'].append([rl(l['L']),3 if l['L'].length>25 else 2.2,[round(float(a),2) for a in l['y']]])
    from shapely.geometry import box
    out['d']=[]
    for q0 in sorted(D49,key=lambda l:l.coords[0][0]):
        c=q0.intersection(box(-3490,-6795,3990,3190));c=max(c.geoms,key=lambda g:g.length) if hasattr(c,'geoms') else c;out['d'].append(['motorway',10.75,'D49',rl(c.simplify(.15)),1])
    print('D49',[(d[3][:2],d[3][-2:],len(d[3])//2) for d in out['d']])
    json.dump(out,open(HERE+'/zlin_mosty.json','w'),ensure_ascii=False,separators=(',',':'));print(len(out['b']),len(out['l']))
