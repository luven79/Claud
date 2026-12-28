"""lide.py – skládá postavy z dat MakeHuman (CC0): tvar těla, oblečení, vlasy, boty, váhy zjednodušené kostry."""
import sys;sys.path.insert(0,'/tmp/claude-0/s/296628641854/scratchpad/modely')
import mh,json,numpy as np
from scipy import sparse
BM,B,_=mh.pack('base.pack');TM,TA,_=mh.pack('targets.pack');CAT=json.load(open(mh.A+'catalog.json'));P0=B['positions'].reshape(-1,3).astype(float);NV=len(P0)
def cil(n):
    o,c,s=TM['targets'][n];f=lambda a:(TA[a+'lo'][o:o+c].astype(np.uint16)|(TA[a+'hi'][o:o+c].astype(np.uint16)<<8)).astype('<i2')*s
    D=np.zeros((NV,3));i=TA['idx'][o:o+c].astype(int);D[i]=np.c_[f('x'),f('y'),f('z')];return D
def telo(pohl,vek,sval=0,vaha=0,vyska=0):
    """vek 0 dítě(asi 12), 1 mladý, 2 starý; sval, vaha, vyska −1..1"""
    st=lambda v,a,b,c:{a:max(0,-v),b:1-abs(v),c:max(0,v)};V=P0.copy();AG={'child':max(0,1-vek),'young':1-abs(vek-1),'old':max(0,vek-1)}
    for a,wa in AG.items():
        if wa<.01:continue
        V+=cil(f'macrodetails/caucasian-{pohl}-{a}')*wa
        for m,wm in st(sval,'minmuscle','averagemuscle','maxmuscle').items():
            for w,ww in st(vaha,'minweight','averageweight','maxweight').items():
                k=wa*wm*ww
                if k<.01:continue
                V+=cil(f'macrodetails/universal-{pohl}-{a}-{m}-{w}')*k
                if vyska:V+=cil(f'macrodetails/height/{pohl}-{a}-{m}-{w}-'+('max' if vyska>0 else 'min')+'height')*k*abs(vyska)
    return V
KO=['hips','spine','chest','neck','head','armL','foreL','handL','armR','foreR','handR','legL','shinL','footL','toeL','legR','shinR','footR','toeR']
ROD=[-1,0,1,2,3,2,5,6,2,8,9,0,11,12,13,0,15,16,17]
par={b['name']:b['parent'] for b in BM['bones']}
def mapa(n):
    while n:
        q=n.replace('.L','').replace('.R','');s='L' if n.endswith('.L') else 'R'
        for a,b in(('foot','foot'),('toe','toe'),('lowerleg','shin'),('upperleg','leg'),('wrist','hand'),('finger','hand'),('metacarpal','hand'),('lowerarm','fore'),('upperarm','arm'),('shoulder','chest'),('clavicle','chest'),('breast','chest'),('neck','neck'),('head','head'),('pelvis','hips'),('root','hips'),('spine01','chest'),('spine02','chest'),('spine03','spine'),('spine04','spine'),('spine05','hips')):
            if q.startswith(a):return KO.index(b+s if b in('foot','toe','shin','leg','hand','fore','arm') else b)
        n=par.get(n)
    return 0
MB=np.array([mapa(b['name']) for b in BM['bones']]);
BN=[b['name'] for b in BM['bones']]
ro=np.repeat(np.arange(NV),np.diff(B['wOff'].astype(int)));W0=sparse.csr_matrix((B['wVal'].astype(float),(ro,MB[B['wBone']])),shape=(NV,19))
# ramenní kost napůl k hrudníku, ať ramena po spuštění paží nevyčnívají
for _s in 'LR':
    _k=[i for i,n in enumerate(BN) if n.startswith('shoulder') and n.endswith(_s)];_m=np.isin(B['wBone'],_k);_a=KO.index('arm'+_s);_x=sparse.csr_matrix((B['wVal'][_m].astype(float)*.45,(ro[_m],np.zeros(_m.sum(),int))),shape=(NV,1)).toarray().ravel();W0=W0.tolil();W0[:,_a]=W0[:,_a].toarray().ravel()[:,None]+_x[:,None];W0[:,2]=W0[:,2].toarray().ravel()[:,None]-_x[:,None];W0=W0.tocsr()
WF=sparse.csr_matrix((B['wVal'].astype(float),(ro,B['wBone'].astype(int))),shape=(NV,len(BN))).toarray()
def prsty(V,uhel=(14,30,24)):
    '''pokrčení prstů do uvolněné ruky (v základní póze)'''
    V=V.copy();O=V.copy()
    for s in 'LR':
        h=lambda f,k:kloub(O,f'finger{f}-{k}.{s}____head');lat=h(2,1)-h(5,1);lat/=np.linalg.norm(lat);palc=h(1,2)
        d=(h(3,2)-h(3,1));n=np.cross(lat,d);n/=np.linalg.norm(n);zn=np.sign((palc-h(3,1))@n) or 1
        for f in(2,3,4,5):
            T=np.eye(4)
            for k in(1,2,3):
                if f'finger{f}-{k}.{s}' not in BN:continue
                a=np.radians(uhel[k-1]*(1+.08*(f-2)));dd=kloub(O,f'finger{f}-{k}.{s}____tail')-h(f,k);
                # otočení kolem příčné osy ruky směrem k dlani
                ax=lat;K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R=lambda q:np.eye(3)+np.sin(q)*K+(1-np.cos(q))*K@K
                r=R(a) if ((R(a)@dd-dd)@n)*zn>0 else R(-a);M=np.eye(4);M[:3,:3]=r;M[:3,3]=h(f,k)-r@h(f,k);T=T@M;w=WF[:,BN.index(f'finger{f}-{k}.{s}')];V+=w[:,None]*((O@T[:3,:3].T+T[:3,3])-O)
    return V
def kloub(V,n):return V[np.array(BM['joints'][n],int)].mean(0)
HL={'hips':'spine05____head','spine':'spine04____head','chest':'spine02____head','neck':'neck01____head','head':'head____head'}
for s in 'LR':HL.update({f'arm{s}':f'upperarm01.{s}____head',f'fore{s}':f'lowerarm01.{s}____head',f'hand{s}':f'wrist.{s}____head',f'leg{s}':f'upperleg01.{s}____head',f'shin{s}':f'lowerleg01.{s}____head',f'foot{s}':f'foot.{s}____head',f'toe{s}':f'toe1-1.{s}____head'})
def klouby(V):return np.array([kloub(V,HL[k]) for k in KO])
def dil(V,f,skryt=None):
    m,a,_=mh.pack('proxies/'+f+'.pack');r=a['refs'].reshape(-1,3).astype(int);w=a['weights'].reshape(-1,3).astype(float);o=a['offsets'].reshape(-1,3);S=np.array([abs(V[s[0]][k]-V[s[1]][k])/s[2] if s else 1. for k,s in enumerate(m.get('scale') or [None]*3)]);X=(V[r]*w[...,None]).sum(1)+o*S
    W=sum(sparse.diags(w[:,k])@W0[r[:,k]] for k in range(3)).toarray();W=np.clip(W,0,None);W/=W.sum(1)[:,None]+1e-9
    n=a['faceSizes'].astype(int);st=np.r_[0,np.cumsum(n)][:-1];fv=a['faceVerts'].astype(int);fu=a['faceUVs'].astype(int);T=[];U=[]
    hv=np.zeros(len(X),bool)
    if skryt is not None and len(skryt):
        h=np.zeros(NV,bool);h[skryt]=True;hv=(h[r]|(abs(w)<1e-4)).all(1)
    # stride 4 pro trojúhelníky?
    pad=len(fv)==4*len(n)
    for i,k in enumerate(n):
        s=i*4 if pad else st[i];v=fv[s:s+k];u=fu[s:s+k]
        if hv[v].all():continue
        for j in range(1,k-1):T.append((v[0],v[j],v[j+1]));U.append((u[0],u[j],u[j+1]))
    return X,np.array(T),np.array(U),a['uvs'].reshape(-1,2).astype(float),W,a['deleteVerts'].astype(int)
