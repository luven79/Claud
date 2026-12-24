exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import collections
O=json.load(open(S+'chstav.json'));sel=[]
for o in O:
    if o[5].startswith('laser') and not(float(o[5].split()[1])>=.66 and o[7]<1.35 or o[8] in(56,192,34,64)):continue
    if o[8] in(76,221,307,324,348,341):continue
    sel.append(o)
print('ručně vybrané',len(sel))
new=[]
have=[pg([[v/10 for v in r] for r in o[0]]) for o in sel]
GW=np.load(S+'mal/dmr2w.npy');print('GW',GW.shape,GW.max())
gw=GW-(224.4413 if GW.max()>150 else 0)
x0w=-3500-GW.shape[1]*2
def gr(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);a=G[np.clip(((z+6800)/2).astype(int),0,G.shape[0]-1),np.clip(((x+3500)/2).astype(int),0,G.shape[1]-1)]
    b=gw[np.clip(((z+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((x-x0w)/2).astype(int),0,GW.shape[1]-1)];return np.where(x<-3500,b,a)
from shapely.geometry import LineString
Q=lambda l,d:[r for a,g in (json.load(open(S+d+f'cuzkv/ZABAGED_POLOHOPIS_{l}.json')) if os.path.exists(S+d+f'cuzkv/ZABAGED_POLOHOPIS_{l}.json') else []) for r in g if len(r)>=4]
MO=[LineString(np.array(r).reshape(-1,2)).buffer(7) for d in('','mal/') for l in(73,67,77) for r in Q(l,d)];TM=STRtree(MO)
allB=B+have;TA=STRtree(allB);C=collections.Counter();done=[]
RU.sort(key=lambda r:-r[0].area)
for P,f,at in RU:
    c0=P.centroid
    if not(-7240<c0.x<3992 and -6795<c0.y<3195) or P.area<12:continue
    ne=[allB[i] for i in TA.query(P)]+[q for q in done if q.intersects(P)]
    U=unary_union([q.buffer(.4) for q in ne]) if ne else Polygon();q0=P.difference(U).buffer(-.9).buffer(.9,join_style=2)
    for q in getattr(q0,'geoms',[q0]):
        if q.is_empty or q.area<12 or q.area/q.length<.85:continue
        a,b,cx,d=q.bounds;X,Y=np.meshgrid(np.arange(math.floor(a)+.5,cx+1),np.arange(math.floor(b)+.5,d+1));m=contains_xy(q.buffer(-.6),X,Y)
        if m.sum()<5:continue
        z=dsm(X[m],Y[m]);g=gr(X[m],Y[m]);h=z-g
        if np.isnan(h).any() or (h>1.9).mean()<.75:C['laser ne']+=1;continue
        if any(MO[i].intersection(q).area>.25*q.area for i in TM.query(q)):C['most']+=1;continue
        sd=np.percentile(h,85)-np.percentile(h,15);k=col(q)
        r_,g_,b_=[int(k[i:i+2],16) for i in(0,2,4)] if k else (0,0,0)
        if not k or 2*g_-r_-b_>12 or sd>2.6 and q.area<200 or r_+g_+b_<110 and sd>1:C['strom/stín']+=1;continue
        q=q.simplify(.15);hm=float(np.median(h));A=q.area
        kd=0 if A<70 and hm<5 else 3 if hm>10 and A<900 else 2 if A>300 else 1 if hm>4.5 else 0
        done.append(q);new.append([[np.round(np.array(r.coords)[:-1]*10).astype(int).ravel().tolist() for r in [q.exterior,*[w for w in q.interiors if Polygon(w).area>6]]],kd,round(float(np.median(z))*10),k,round(A),f[:12]+f[-7:-5],round(hm,1),round(float(sd),1),-1]);C['nové '+f[-10:-5]]+=1
print(C,len(new),'plocha',sum(o[4] for o in new),np.percentile([o[4] for o in new],[10,50,90]) if new else '')
json.dump(sel+new,open(S+'chvse.json','w'))
new.sort(key=lambda o:-o[4]);json.dump([[o[4],sum(o[0][0][::2])/len(o[0][0])*2/10,sum(o[0][0][1::2])/len(o[0][0])*2/10,o[6]] for o in new],open(S+'chn.json','w'))
