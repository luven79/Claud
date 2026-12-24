# barva střech, které z velké části kryjí panely: poměr ortofota mimo panely a celé střechy; python3 solc.py [-zapis]
exec(open('/tmp/claude-0/s/296628641854/scratchpad/solb.py').read().split("P=.125;out=[]")[0].replace("int(sys.argv[1]),int(sys.argv[2])","0,1"))
P_=json.load(open(Z+'zlin_doplnky.json'))['p'];from shapely import STRtree as ST
def rc(e,g=.35):
    a=math.radians(e[4]/10);c,s=math.cos(a),math.sin(a);w_,h=e[2]/20+g,e[3]/20+g;return Polygon([(e[0]/10+u*c-v*s,e[1]/10+u*s+v*c) for u,v in((-w_,-h),(w_,-h),(w_,h),(-w_,h))])
R=[rc(e) for e in P_];TT=ST(R);n_=0
for fn in('zlin_domy.json','zlin_zapad.json','zlin_doplnky.json'):
    j=json.load(open(Z+fn))
    for i,e in enumerate(j['n']):
        if len(e)<6 or not isinstance(e[5],str) or len(e[0])<6:continue
        q=Polygon(np.array(e[0],float).reshape(-1,2)/10);q=q if q.is_valid else q.buffer(0);k=[R[int(t)] for t in TT.query(q)]
        if not k:continue
        u=unary_union(k);cov=u.intersection(q).area/q.area
        if cov<.3:continue
        free=q.buffer(-.8).difference(u);x0,z0,x1,z1=q.bounds;X,Y=np.meshgrid(np.arange(x0,x1,.25),np.arange(z0,z1,.25));X,Y=X.ravel(),Y.ravel();sh=(1.,.5);col=np.full((len(X),3),np.nan)
        for a in range(int(x0//250),int((x1+2)//250)+1):
            for b in range(int(z0//250),int((z1+2)//250)+1):
                t=tile(a,b)
                if t is None:continue
                xx,yy=((X+sh[0]-a*250)*8).astype(int),((Y+sh[1]-b*250)*8).astype(int);m=(xx>=0)&(xx<t.shape[1])&(yy>=0)&(yy<t.shape[0]);col[m]=t[yy[m],xx[m]]
        ma=contains_xy(q,X,Y);mf=contains_xy(free,X,Y) if not free.is_empty else np.zeros(len(X),bool)
        if mf.sum()<60:continue
        ca,cf=np.nanmedian(col[ma],0),np.nanpercentile(col[mf],88 if cov>.5 else 65,axis=0);old=np.array([int(e[5][t:t+2],16) for t in(0,2,4)],float);new=np.clip(old*(cf+4)/(ca+4),0,206)
        if new.mean()<old.mean()+12:continue
        n_+=1;e[5]='%02x%02x%02x'%tuple(new.astype(int))
        if n_<12:print(fn,i,[round(v) for v in q.centroid.coords[0]],round(cov,2),old.astype(int),new.astype(int))
    if '-zapis' in sys.argv:json.dump(j,open(Z+fn,'w'),separators=(',',':'),ensure_ascii=False)
print(n_)
