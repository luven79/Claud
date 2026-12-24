# doplnění dalších panelů (sola/rsel.json) ke stávajícím; jen na střeše, v osách domu a bez překryvu; python3 solzz.py [-zapis]; původně: vybrané solární panely -> zlin_doplnky.json klíč p: [x,z (dm), šířka, výška (dm), úhel °, 1 = kratší strana panelu ve směru z]
exec(open('/tmp/claude-0/s/296628641854/scratchpad/solb.py').read().split("P=.125;out=[]")[0].replace("int(sys.argv[1]),int(sys.argv[2])","0,1"))
NS={};exec(open(S+'chst0.py').read(),NS);dsm=NS['dsm'];GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,NS['G']]);gr=lambda x,z:GW[np.clip(((np.asarray(z)+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((np.asarray(x)+7250)/2).astype(int),0,GW.shape[1]-1)]
BB=dict(B);byb={};out=[];J=json.load(open(S+'sola/doplnky_pred.json'));ZAK={tuple(v) for v in json.load(open(S+'sola/zak.json'))} if os.path.exists(S+'sola/zak.json') else set()
SEL=json.load(open(S+'sola/rsel.json'));cnt={};Z2=json.load(open(S+'sola/zak2.json')) if os.path.exists(S+'sola/zak2.json') else []
for e in SEL:
    n=cnt.get(e[0],0);cnt[e[0]]=n+1;e.append(n)
    if (e[0],n) in ZAK or any(abs(e[1]-a)<.05 and abs(e[2]-b)<.05 for a,b in Z2):continue
    q=BB[e[0]];q=q if q.is_valid else q.buffer(0);g=max(q.geoms,key=lambda t:t.area) if hasattr(q,'geoms') else q;c=np.array(g.exterior.coords);d=np.diff(c,axis=0);L=np.hypot(*d.T);an=np.degrees(np.arctan2(d[:,1],d[:,0]))
    dv=np.abs((an-e[5]+45)%90-45)
    if L[dv<7].sum()<.3*L.sum():continue
    byb.setdefault(e[0],[]).append(e)
for L in byb.values():L.sort(key=lambda e:-e[3]*e[4])
def pol(o):
    a=math.radians(o[4]/10);c,s=math.cos(a),math.sin(a);return Polygon([(o[0]/10+(u*c-v*s)/20,o[1]/10+(u*s+v*c)/20) for u,v in((-o[2],-o[3]),(o[2],-o[3]),(o[2],o[3]),(-o[2],o[3]))])
used=[pol(o) for o in J['p']];VID=[];st={'mimo':0,'dup':0}
def rect(e,dx,dz):
    a=math.radians(e[5]);c,s=math.cos(a),math.sin(a);return Polygon([(e[1]+dx+u*c-v*s,e[2]+dz+u*s+v*c) for u,v in((-e[3]/2,-e[4]/2),(e[3]/2,-e[4]/2),(e[3]/2,e[4]/2),(-e[3]/2,e[4]/2))])
for i,L in byb.items():
    q=BB[i];q=q if q.is_valid else q.buffer(0);hs=[]
    for e in L:
        X,Y=np.array([e[1]-1.,e[1]-1.]),np.array([e[2]-.5,e[2]-.5]);hs.append(float(np.ravel(dsm(X,Y)-gr(X,Y))[0]))
    h=min(40,max(3,float(np.median(hs))));px,pz=-.13*h,-.065*h;best=None;qq=q.buffer(-.15)
    for dx in np.arange(-3.6,1.3,.3):
        for dz in np.arange(-2.4,1.3,.3):
            out_=sum(rect(e,dx,dz).difference(qq).area for e in L);c=out_*3+.6*math.hypot(dx-px,dz-pz)
            if best is None or c<best[0]:best=(c,dx,dz)
    for e in L:
        r=rect(e,best[1],best[2])
        if r.intersection(q).area<.8*r.area:st['mimo']+=1;continue
        if any(r.intersects(u) and r.intersection(u).area>.18*min(r.area,u.area) for u in used if abs(u.centroid.x-e[1])<30 and abs(u.centroid.y-e[2])<30):st['dup']+=1;continue
        used.append(r);VID.append([i,e[10],e[1],e[2],e[3],e[4],e[5],best[1],best[2]]);out.append([round((e[1]+best[1])*10),round((e[2]+best[2])*10),round(e[3]*10),round(e[4]*10),round(e[5]*10)%3600,e[9]])
print(len(out),st,'m2',sum(o[2]*o[3] for o in out)//100);json.dump(VID,open(S+'sola/vid.json','w'))
if '-zapis' in sys.argv:J2=json.load(open(Z+'zlin_doplnky.json'));J2['p']=J['p']+out;json.dump(J2,open(Z+'zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False)
