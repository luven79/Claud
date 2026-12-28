"""Stromy uvnitř nebo těsně u zaparkovaných aut: kmen se odsune na nejbližší místo mimo auta, vozovku a dlažbu, jinak se vyřadí. python3 strau.py sv/X [zapis]"""
import sys,json,numpy as np
from scipy.spatial import cKDTree as K
exec(open('strf.py').read().split("s=spatne(x,z);print")[0])
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);ax,az,at=A[:,0]/10,A[:,1]/10,np.radians(A[:,2]);tA=K(np.c_[ax,az])
def vaute(X,Y,m=.35):
    r=np.zeros(len(X),bool)
    for k,q in enumerate(tA.query_ball_point(np.c_[X,Y],3.4)):
        for i in q:
            dx,dz=X[k]-ax[i],Y[k]-az[i];u=dx*np.cos(at[i])+dz*np.sin(at[i]);v=-dx*np.sin(at[i])+dz*np.cos(at[i])
            if abs(u)<2.2+m and abs(v)<.9+m:r[k]=1;break
    return r
s0=spatne(x,z);b=np.flatnonzero(((vaute(x,z)|(s0>0))&~ru)|(ru&(s0==3)));print('stromů v autech',len(b),'ručních',int((vaute(x,z)&ru).sum()));nx=np.full(len(b),np.nan);nz=nx.copy();zb=np.arange(len(b))
for d in(.5,1,1.5,2,2.5,3,3.5):
    for k in range(16):
        if not len(zb):break
        X=np.round(x[b[zb]]+d*np.cos(k*.3927),1);Y=np.round(z[b[zb]]+d*np.sin(k*.3927),1);ok=(spatne(X,Y)==0)&(pv(X,Y)>=4)&~vaute(X,Y);nx[zb[ok]]=X[ok];nz[zb[ok]]=Y[ok];zb=zb[~ok]
NECH=[(-448.3,302.6),(-442,298.4),(-441.4,300.6),(-434.8,294),(-428.6,289.8),(-422.8,286.2),(-416.7,280.9)]   # skutečné stromy na dláždění u náměstí Práce
sir=[]
for q in zb:
    if any(np.hypot(x[b[q]]-u,z[b[q]]-w)<1.2 for u,w in NECH):sir.append(q);continue
    a,c=x[b[q]],z[b[q]];an=np.arange(12)*.5236;R1=tr(a+2.4*np.cos(an),c+2.4*np.sin(an));Pk=pv(a+2.4*np.cos(an),c+2.4*np.sin(an))
    if s0[b[q]]!=3 and not vaute(x[b[q:q+1]] if 0 else np.array([a]),np.array([c]))[0] and not np.isin(R1,(2,3)).any() and ((R1==1)|(Pk==3)).mean()>.85:sir.append(q)
print('v široké dlažbě nechat',len(sir));b=np.delete(b,sir);nx=np.delete(nx,sir);nz=np.delete(nz,sir);zb=np.flatnonzero(np.isnan(nx))
print('posunout',(~np.isnan(nx)).sum(),'vyřadit',len(zb))
print([(round(float(x[i]),1),round(float(z[i]),1),int(s0[i])) for i in b])
if 'zapis' in sys.argv:
    f=Z+'zlin_sirky.json';D=json.load(open(f));o=D['st'];st={(o[i],o[i+1]):o[i+2:i+4] for i in range(0,len(o),4)};cil={tuple(v):k for k,v in st.items() if v[0] is not None};n=0
    for i,a,c in zip(b,nx,nz):
        k=(int(t[i,0]),int(t[i,1]));k=cil.get(k,k);st[k]=[None,None] if np.isnan(a) else [int(round(a*10)),int(round(c*10))];n+=1
    D['st']=[w for k,v in st.items() for w in(*k,*v)];json.dump(D,open(f,'w'),separators=(',',':'),ensure_ascii=False);print('zapsáno',n,len(D['st'])//4)
