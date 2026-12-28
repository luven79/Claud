"""osy73z.py [zapis] – zapíše nové osy a šířky z osy73f.json (po ruční kontrole pruhů ortofota) do ox (zlin_sirky.json) a rds2.txt. Vždy vychází ze zaloha73o."""
import json,math,sys,numpy as np
from collections import defaultdict
from shapely.geometry import LineString,Point
from shapely import STRtree
import osy73s as O
P=O.P;D=O.D;B='zaloha73o/';Z='/home/user/Claud/zlin3d/'
F={int(k):v for k,v in json.load(open('osy73f.json')).items()};U,FF=json.load(open('osy73r.json'));SW={i:o for i,o in json.loads(json.loads(open('swo.txt').read()[5:]))}
NE=[1,2,3,9,10,12,15,16,19,22,39,54,66,68, 72,79,84,87,91,92,98,103,120,124];MAN={18:(-4.8,1.6),60:(-3.4,2.5),63:(-1.7,2.4),74:(-3.4,3.7),76:(-1.8,3.3),80:(-1.8,3.3),88:(-2.6,2.7),95:(-2.5,1.1),102:(-2.5,1.6),104:(-3.1,3.7),109:(-3.1,2.5),110:(-2.5,2.6),111:(-1.5,3.6),113:(-3.9,2.2),115:(-1.3,3.),128:(-3.,3.7),131:(-2.2,2.9),134:(-2.8,3.1)}
FT=('footway','path','cycleway','pedestrian');PR=set(U);out={U[i] for i in NE}|{9624,867,5118,8346,1118,4691,467,9128,1394,6287,6436,6464,6422}
T={}
for k,(K,s,w) in F.items():
    if k in out:continue
    K=np.array(K);s=np.array(s,'f8');w0=P[k][2] or 5;L=D[k][0][-1]
    if k in PR and U.index(k) in MAN:
        a,b=MAN[U.index(k)];T[k]=[np.array([0.]),np.array([(a+b)/2]),round(b-a-.1,1)];continue
    if k==6005:w=5.5
    if k in SW:   # na straně s chodníkem u obrubníku platí okraj z modelu (měření končí až za chodníkem)
        o=SW[k];r={-1:0,1:0}
        for q in range(0,len(o),3):r[o[q]]+=min(o[q+2],L)-min(o[q+1],L)
        a,b=K[:,1].copy(),K[:,2].copy();h=w0/2
        if r[-1]>.3*L:a=np.where(a<-h,np.minimum(-h,a+1.9),a)
        if r[1]>.3*L:b=np.where(b>h,np.maximum(h,b-1.9),b)
        s=(a+b)/2;tw=float(np.median(b-a))-.3;w=round(tw,1) if abs(tw-w0)>.7 else w0
        if abs(s).max()<.45 and w==w0:continue
    T[k]=[K[:,0],s,w]
T[6065]=[np.array([0.]),np.array([-1.4]),7.7]
JAT=np.array([[0,-6.2,2.0],[60,-6.2,2.0],[110,-5.2,2.1],[170,-5.2,2.4],[210,-5.5,2.6],[290,-5.4,2.6],[328,-4.7,2.9],[345,-4.3,1.4],[395,-4.3,1.6],[412,-5.1,2.5],[470,-5.1,2.6],[500,-5.2,2.0],[568,-5.3,2.4]]);T[6084]=[JAT[:,0],(JAT[:,1]+JAT[:,2])/2,7.6]
xy=lambda l:np.array(l,'f8').reshape(-1,2)
RD=('primary','secondary','tertiary','residential','unclassified','motorway','service','track');gr=lambda c:0 if c in FT+('steps',) else 1
KN=defaultdict(list)
for p in P.values():
    q=xy(p[4]);
    if len(q)<2:continue
    q=q[np.r_[True,np.hypot(*np.diff(q,axis=0).T)>.05]]
    if len(q)<2:continue
    for e,d in((0,q[1]-q[0]),(-1,q[-2]-q[-1])):KN[tuple(np.round(q[e],0))].append((p[0],e,d/(np.hypot(*d) or 1)))
def osa(k):
    q=xy(P[k][4]);q=q[np.r_[True,np.hypot(*np.diff(q,axis=0).T)>.05]];return q
def posun(k,e):
    q=osa(k);d=q[1]-q[0] if e==0 else q[-1]-q[-2];u=d/np.hypot(*d);t,s,w=T[k];L=np.hypot(*np.diff(q,axis=0).T).sum();return np.array([-u[1],u[0]])*np.interp(0 if e==0 else L,t,s)
def konec(k,e):
    q=osa(k);d=q[1]-q[0] if e==0 else q[-2]-q[-1];u=d/np.hypot(*d);N=[r for r in KN[tuple(np.round(q[e],0))] if r[0]!=k and u@r[2]<-.8 and gr(P[r[0]][1])==gr(P[k][1])]
    if not N:return None
    M=[posun(r[0],r[1]) for r in N if r[0] in T];return (posun(k,e)+sum(M))/(1+len(M)) if M else np.zeros(2)
def rdp(p,e=.06):
    if len(p)<3:return p
    a,b=p[0],p[-1];d=b-a;l=np.hypot(*d) or 1;h=np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/l;i=int(h.argmax());return np.r_[rdp(p[:i+1],e)[:-1],rdp(p[i:],e)] if h[i]>e else p[[0,-1]]
def nova(k):
    q=osa(k);D_=np.hypot(*np.diff(q,axis=0).T);s=np.r_[0,np.cumsum(D_)];L=s[-1];t=np.unique(np.r_[s,np.arange(0,L,5)]);t=t[np.r_[True,np.diff(t)>.4]];t[-1]=L
    f=lambda a:np.c_[np.interp(a,s,q[:,0]),np.interp(a,s,q[:,1])];u=f(np.minimum(t+2.5,L))-f(np.maximum(t-2.5,0));u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]];o=n*np.interp(t,T[k][0],T[k][1])[:,None]
    for e in(0,-1):
        c=konec(k,e)
        if c is not None:r=np.clip((t if e==0 else L-t)/min(14,L*.45),0,1);r=r*r*(3-2*r);o=o*r[:,None]+c*(1-r)[:,None]
    return rdp(f(t)+o)
N={k:nova(k) for k in T}
# konec cesty, který ležel na posunuté cestě, dotáhnout na její novou osu (jinak mezera nebo přesah)
IDS=[p[0] for p in P.values() if len(p[4])>=4];GO={k:LineString(xy(P[k][4])) for k in IDS};GN={k:LineString(N[k]) for k in N};TR=STRtree([GO[k] for k in IDS]);dot=0;MZ=[]
for k in IDS:
    if P[k][1]=='steps' or P[k][5] or P[k][6]:continue
    q=xy(P[k][4])
    for e in(0,-1):
        J=[IDS[j] for j in TR.query(Point(q[e]),predicate='dwithin',distance=.4) if IDS[j]!=k and IDS[j] in GN]
        J=[j for j in J if gr(P[j][1])>=gr(P[k][1])]
        if not J:continue
        now=N[k][e] if k in N else q[e];g,j=min((GN[j].distance(Point(now)),j) for j in J)
        lim=(P[k][2] or 5)/2*.5 if k not in N else .5
        if g<max(.35,lim) or g>4:continue
        # když koncem navazuje na jinou neposunutou cestu, nech
        if any(GO[IDS[j2]].distance(Point(q[e]))<.4 and IDS[j2]!=k and IDS[j2] not in GN and gr(P[IDS[j2]][1])==gr(P[k][1]) for j2 in TR.query(Point(q[e]),predicate='dwithin',distance=.4)):MZ.append((k,j,round(g,2),now.round().tolist()));continue
        c=np.array(GN[j].interpolate(GN[j].project(Point(now))).coords[0]);l=(N[k] if k in N else q).copy();l=np.r_[l,[c]] if e==-1 else np.r_[[c],l]
        # místo přidání bodu posunout konec, když je posun malý proti délce
        m=l[:-1] if e==0 else l[1:]
        l2=(N[k] if k in N else q).copy();l2[e]=c
        N[k]=l2;dot+=1
        if k not in T:T[k]=[None,None,P[k][2]]
print('opravených cest',len(F),'přijato',len([k for k in T if T[k][0] is not None]),'dotaženo konců',dot,'mezery u uzlů',len(MZ),MZ[:12])
vz=[(k,round(float(np.hypot(*(N[k]-0)[0])),1)) for k in N if not np.isfinite(N[k]).all()];print('nan',vz)
if __name__=='__main__':
    json.dump({str(k):[np.round(v,2).ravel().tolist(),T[k][2]] for k,v in N.items()},open('osy73z.json','w'))
    if 'zapis' in sys.argv:
        S=json.load(open(B+'zlin_sirky.json'));key=lambda l:(round(l[0],1),round(l[1],1),round(l[-2],1),round(l[-1],1),len(l));OX={}
        for i,e in enumerate(S['ox']):
            for j,l in enumerate(e[5]):OX[key(l)]=(i,j)
        H={e[0] for e in S['ox']};a=b=0;nej=[];wox={}
        R,ZB,PP=json.loads(json.loads(open(B+'rds2.txt').read()[5:]));nf=[];kk=lambda l:(round(l[0]),round(l[1]));RK=defaultdict(list)
        for i,r in enumerate(R):RK[kk(r[2])].append(i)
        # úseky jedné ulice rozdělené v ox mají jednu šířku; když se liší návrhy, platí delší
        for k,l in N.items():
            o=P[k][4];w=T[k][2];ln=np.round(l,2).ravel().tolist();q=OX.get(key(o))
            if q:
                S['ox'][q[0]][5][q[1]]=ln;b+=1;wox.setdefault(q[0],[]).append((LineString(l).length,w))
            elif k in H:nej.append(k);continue
            else:S['ox'].append([k,o[0],o[1],0,w if w!=P[k][2] else 0,[ln]]);a+=1
            c=[i for i in RK[kk(o)] if math.hypot(R[i][2][0]-o[0],R[i][2][1]-o[1])<.6 and math.hypot(R[i][2][-2]-o[-2],R[i][2][-1]-o[-1])<.6] or [i for x in(-1,0,1) for y in(-1,0,1) for i in RK[(round(o[0])+x,round(o[1])+y)] if math.hypot(R[i][2][-2]-o[-2],R[i][2][-1]-o[-1])<.8]
            if not c:nf.append(k)
            else:
                c=min(c,key=lambda i:abs(len(R[i][2])-len(o)));R[c]=[R[c][0],w or R[c][1],ln]
        for i,v in wox.items():
            w=max(v)[1];S['ox'][i][4]=w or 0
        print('ox nových',a,'přepsaných',b,'nejasné',nej,'v rds2 nenalezeno',len(nf),nf[:20])
        # Jateční: úzké místo u haly (t 332–402) má vlastní šířku
        e=[e for e in S['ox'] if e[0]==6084][0];l=xy(e[5][0]);g=LineString(l);from shapely.ops import substring
        U_=[np.round(np.array(substring(g,a,b).coords),2).ravel().tolist() for a,b in((0,336),(336,402),(402,g.length))];e[5]=U_;e[4]=[7.6,5.9,7.6];q=e[5]
        i=[i for i,r in enumerate(R) if r[2]==np.round(N[6084],2).ravel().tolist()][0];c=R[i][0];R[i:i+1]=[[c,w,l] for w,l in zip(e[4],U_)]
        json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
