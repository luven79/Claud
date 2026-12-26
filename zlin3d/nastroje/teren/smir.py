"""Smíření profilů: cesty, které se potkávají (křižovatka, chodník u ulice), dostanou v místě dotyku stejnou výšku.
Rozdíl se rozdělí podle důležitosti (hlavní ulice se skoro nehne) a rozloží plynule podél cesty. Skok nad .7 m (zeď, podchod) zůstává.
pas.npz -> pas.npz (původní v pas_pred.npz); mřížka pasT.npy se posune stejně."""
import numpy as np,sys,shutil
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/296628641854/scratchpad/';shutil.copy(S+'pas.npz',S+'pas_pred.npz')
p={k:v for k,v in np.load(S+'pas.npz').items()};X,Z,Y,V,K,I,A=[p[k] for k in'XZYVKIA'];Y=Y.astype('f8');Y0=Y.copy()
TU=np.array([0.3,1,3,9.,8.])[[0,1,2,3,4]]          # tuhost: chodník, příjezd, ulice, kolej, hlavní
BI=2.;nb=np.zeros(I.max()+2,int);np.maximum.at(nb,I+1,(A/BI).astype(int)+2);of=np.cumsum(nb);key=of[I]+(A/BI+.5).astype(int);N=of[-1]+4
# dvojice bodů různých cest do 1,5 m
T=cKDTree(np.c_[X,Z]);pr=[]
gx=np.floor((X+7300)/250).astype(int);st=T.query_pairs(1.5,output_type='ndarray') if len(X)<4e5 else None
if st is None:
    o=np.argsort(X);P=[]
    for a in np.array_split(o,40):
        x0,x1=X[a].min()-1.5,X[a].max()+1.5;b=np.flatnonzero((X>=x0)&(X<=x1));t=cKDTree(np.c_[X[b],Z[b]]);q=t.query_pairs(1.5,output_type='ndarray');i,j=b[q[:,0]],b[q[:,1]];m=(I[i]!=I[j])&(np.minimum(X[i],X[j])>=X[a].min())&((np.minimum(X[i],X[j])<X[a].max())|(a[-1]==o[-1]));P.append(np.c_[i,j][m])
    st=np.vstack(P)
i,j=st.T;w=np.exp(-((X[i]-X[j])**2+(Z[i]-Z[j])**2)/.8**2);print('dvojic',len(i))
def stav(y,nm):
    d=abs(y[i]-y[j]);print(nm,'dvojice >5 cm %.3f >10 cm %.3f >20 cm %.3f >70 cm %.3f'%tuple((d>v).mean() for v in(.05,.1,.2,.7)))
stav(Y,'před ')
gk=lambda q,s:nd.gaussian_filter1d(q,s,mode='constant')
IB=np.zeros(N,int);IB[key]=I;hr=np.zeros(N,bool)
def hl(q,sg):   # vyhlazení jen uvnitř jedné cesty (mezi cestami je v poli mezera zrcadlena nulou)
    r=np.zeros_like(q);n=int(3*sg)+1
    for k in range(-n,n+1):
        g=np.exp(-(k/sg)**2/2);z=np.roll(q,k);z[IBr[k]]=0;r+=g*z
    return r
IB=np.repeat(np.arange(len(nb)),np.r_[nb[1:],4][:len(nb)]) if False else np.searchsorted(of,np.arange(N),side='right')
SG=4.;IBr={k:np.roll(IB,k)!=IB for k in range(-14,15)}
for it in range(14):
    d=Y[j]-Y[i];g=w*(np.clip((.7-abs(d))/.2,0,1));si,sj=TU[K[i]],TU[K[j]]
    s=np.bincount(key[i],g*d*sj/(si+sj),N)+np.bincount(key[j],-g*d*si/(si+sj),N);c=np.bincount(key[i],g,N)+np.bincount(key[j],g,N)
    m=s/np.maximum(c,1e-6)*(c>.05);h=(c>.05)*1.;D=hl(m*h,SG if it<9 else 1.6)/(hl(h,SG if it<9 else 1.6)+(1.2 if it<9 else .5));Y=Y+.9*D[key]
    # vodítko: posuny se v řetězu sousedních cest nesmějí sčítat (jinak cesta odejde od laseru i o 1,7 m)
    q=Y-Y0;e=abs(q);Y=Y0+np.sign(q)*np.where(e<.2,e,.2+.15*np.tanh((e-.2)/.15))
    if it in(4,8,13):stav(Y,'kolo %d'%it)
dl=Y-Y0;print('posun |>1 cm| %.3f, p99 %.2f, max %.2f'%((abs(dl)>.01).mean(),np.percentile(abs(dl),99),abs(dl).max()))
p['Y']=Y;np.savez(S+'pas.npz',**p)
G=np.load(S+'pasT.npy');gi=np.clip(((Z+6800)/2).astype(int),0,G.shape[0]-1);gj=np.clip(((X+7250)/2).astype(int),0,G.shape[1]-1);n=gi*G.shape[1]+gj;ok=abs(np.nan_to_num(G.ravel()[n],nan=1e9)-Y0)<.3
a=np.bincount(n[ok],dl[ok],G.size);b=np.bincount(n[ok],minlength=G.size);G+=(a/np.maximum(b,1)).reshape(G.shape).astype('f4');np.save(S+'pasT.npy',G)
