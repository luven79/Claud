# garaze.py x0,z0,x1,z1 out : stavby, které RÚIAN vede jako garáž -> stěna s vraty (kde je před stěnou zpevněná plocha a vjezd od cesty)
import sys
S='/tmp/claude-0/s/296628641854/scratchpad/';h=open(S+'zahrady.py').read();h=h[:h.index("# hrany pozemků")]+h[h.index("_c={}"):h.index("OF=np.arange")];exec(h)
RU=[]
for d in('cuzkv/','mal/cuzkv/'):
    for a,g in json.load(open(S+d+'RUIAN_3.json')):
        if g and a.get('zpusobvyuzitikod')==18:
            p=pg(g[0]);
            if p.area>8 and p.intersects(BX):RU.append((p,a.get('kod')))
sk=set();RU=[p for p,k in RU if not(k in sk or sk.add(k))];res=[];no=0;bez=0
for p in RU:
    c=p.representative_point();b=[BU[i] for i in TB.query(p) if BU[i].intersection(p).area>.55*p.area and BU[i].area<p.area*1.8+6]
    if not b or p.area>900:no+=1;continue
    q=max(b,key=lambda q:q.intersection(p).area).simplify(.25)
    if q.geom_type!='Polygon':no+=1;continue
    oth=[BU[i] for i in TB.query(q.buffer(3)) if BU[i].intersection(q).area<.5*q.area];ou=unary_union(oth) if oth else None
    C=list(q.exterior.coords);cw=q.exterior.is_ccw;best=None
    for (ax,ay),(bx,by) in zip(C,C[1:]):
        L=math.hypot(bx-ax,by-ay)
        if L<2.3:continue
        ux,uy=(bx-ax)/L,(by-ay)/L;nx,ny=(uy,-ux) if cw else (-uy,ux);mx,my=(ax+bx)/2,(ay+by)/2
        if q.contains(Point(mx+nx*.3,my+ny*.3)):nx,ny=-nx,-ny
        fr=Polygon([(ax+nx*.2,ay+ny*.2),(bx+nx*.2,by+ny*.2),(bx+nx*4,by+ny*4),(ax+nx*4,ay+ny*4)])
        if ou is not None and ou.intersection(fr).area>.3*fr.area:continue
        t=np.linspace(.15,.85,9)*L;o=np.linspace(1.6,5,12);v=smp((ax+ux*t)[:,None]+nx*o,(ay+uy*t)[:,None]+ny*o)
        if np.isnan(v).any():continue
        ex=2*v[...,1]-v[...,0]-v[...,2];pv=float((ex<10).mean())                          # zpevněno i ve stínu (není zelené)
        dr=min((RD[i].distance(Point(mx+nx*2,my+ny*2)) for i in TR.query(Point(mx,my).buffer(40))),default=40)
        gz=float(GR(np.array([mx+nx*3]),np.array([my+ny*3]))[0]);gm=float(GR(np.array([c.x]),np.array([c.y]))[0])
        sc=pv*1.6-dr/22-max(0,gz-gm-.6)*.8+(.15 if L<=8 or L>=min(9,q.length/4) else 0)
        if best is None or sc>best[0]:best=(sc,pv,dr,ax,ay,bx,by,L,nx,ny)
    if best is None or best[1]<.55 or best[0]<.35:bez+=1;continue
    _,pv,dr,ax,ay,bx,by,L,nx,ny=best
    if (bx-ax)*ny-(by-ay)*nx<0:ax,ay,bx,by=bx,by,ax,ay
    res.append([round(v,1) for v in(ax,ay,bx,by)])
json.dump(res,open(S+OUT,'w'));print('garáží',len(RU),'s vraty',len(res),'bez dokladu',bez,'není v modelu',no)
