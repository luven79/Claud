# vybrané solární panely -> zlin_doplnky.json klíč p: [x,z (dm), šířka, výška (dm), úhel °, 1 = kratší strana panelu ve směru z]
exec(open('/tmp/claude-0/s/296628641854/scratchpad/solb.py').read().split("P=.125;out=[]")[0].replace("int(sys.argv[1]),int(sys.argv[2])","0,1"))
NS={};exec(open(S+'chst0.py').read(),NS);dsm=NS['dsm'];GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,NS['G']]);gr=lambda x,z:GW[np.clip(((np.asarray(z)+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((np.asarray(x)+7250)/2).astype(int),0,GW.shape[1]-1)]
A=[e for w in range(4) for e in json.load(open(S+f'sola/b{w}.json'))];A.sort(key=lambda e:-e[6]*min(2,(e[3]*e[4])**.25));ok=json.load(open(S+'sola/ok.json'));BB=dict(B);out=[];byb={}
for k in ok:byb.setdefault(A[k][0],[]).append(A[k])
for e in json.load(open(S+'sola/okz.json')):byb.setdefault(e[0],[]).append(e)
for e in json.load(open(S+'sola/add.json'))[130:]:byb.setdefault(e[0],[]).append(e)
for L in byb.values():L.sort(key=lambda e:-e[3]*e[4])
used=[];st={'mimo':0,'dup':0}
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
        if any(r.intersects(u) and r.intersection(u).area>.3*r.area for u in used if abs(u.centroid.x-e[1])<30 and abs(u.centroid.y-e[2])<30):st['dup']+=1;continue
        used.append(r);out.append([round((e[1]+best[1])*10),round((e[2]+best[2])*10),round(e[3]*10),round(e[4]*10),round(e[5]*10)%3600,e[9]])
print(len(out),st);f=Z+'zlin_doplnky.json';j=json.load(open(f));j['p']=out;json.dump(j,open(f,'w'),separators=(',',':'),ensure_ascii=False)
