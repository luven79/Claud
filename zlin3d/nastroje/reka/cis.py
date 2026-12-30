import json,numpy as np,sys
exec(open('tok/kor.py').read().split("if __name__")[0])
from shapely.ops import substring
def uzke(P):
    # uzke koryto: dno (do 3 m od osy) proti okrajum 3-6 m po obou stranach
    d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;N=np.stack([-d[:,1],d[:,0]],1);o=np.arange(-9,9.1,1);H=dmr(P[:,0,None]+N[:,0,None]*o,P[:,1,None]+N[:,1,None]*o)
    im=H[:,6:13].argmin(1)+6;r=np.arange(len(P));return np.minimum(H[r,np.maximum(0,im-3)],H[r,np.minimum(18,im+3)])-H[r,im]
O={};nm=0;tot=0;OF=[]
KEEP=[]
for k,(c,w,tu,l) in enumerate(W):
    q=[(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)]
    if tu or c=='river' or len(q)<2:continue
    g=LineString(q)
    if g.length<18:KEEP.append(g);continue
    S,P,h,im=kory(g);zb=np.array([dn(ts,su,Point(p)) for p in P]);ne=zb>12
    hu=uzke(P)
    K=7 if len(hu)>=7 else 3;nk=np.convolve(hu<.45,np.ones(K)/K,'same')>.45
    b=ne&nk;ok=~ne&(h>.4);OF+=list(np.abs(im[ok]))
    # kratke mezery zaplnit, kratke zbytky (do 14 m) zahodit
    from itertools import groupby
    for val,ml in ((False,4),(True,4)):
        i=0
        for v,gr in groupby(list(b)):
            n=len(list(gr))
            if v==val and n<ml and not(val and n==0):b[i:i+n]=not val
            i+=n
    if not b.any():KEEP.append(g);continue
    tot+=b.sum()*g.length/(len(S)-1);out=[];i=0
    for v,gr in groupby(list(b)):
        n=len(list(gr))
        if not v and n>1:
            s=substring(g,S[i],S[i+n-1]);out.append([[round(a*10),round(e*10)] for a,e in s.coords]);KEEP.append(s)
        i+=n
    O[f'{l[0]},{l[1]},{len(l)}']=[sum(p,[]) for p in out]
print('zmenenych',len(O),'zruseno m',round(tot),'posun osy od dna p50/75/90',np.percentile(OF,[50,75,90]))
# chybejici povrchove toky s korytem u domu a cest
tk=STRtree(KEEP)
D=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))
skB=np.load('skB.npy',mmap_mode='r')
def blizko(x,z,r=45):
    a=int((z+6800)*2);b=int((x+7250)*2);return skB[max(0,a-2*r):a+2*r:4,max(0,b-2*r):b+2*r:4].any()
N=[];vs=0
riv=[LineString([(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)]) for c,w,tu,l in W if c=='river' and len(l)>3];tr=STRtree(riv)
for g in su:
    if g.length<65:continue
    n=max(3,int(g.length/4)+1);S=np.linspace(0,g.length,n);P=np.array([g.interpolate(s).coords[0] for s in S])
    inn=(P[:,0]>-7230)&(P[:,0]<3980)&(P[:,1]>-6780)&(P[:,1]<3180)
    if inn.sum()<4:continue
    far=np.array([dn(tk,KEEP,Point(p))>9 and dn(tr,riv,Point(p))>16 for p in P])&inn
    vs+=far.sum()*4
    if far.sum()<5:continue
    hh=np.zeros(n);Si,Pi,h,im=kory(g);hh=np.interp(S,Si,h)
    bl=np.array([f and blizko(*p) for f,p in zip(far,P)])
    m=far&(np.convolve(hh>.45,np.ones(7)/7,'same')>.5);bl=np.convolve(bl,np.ones(15),'same')>0;m&=bl
    i=0
    for v,gr in groupby(list(m)):
        k=len(list(gr))
        if v and k>6:N.append((round(k*4),round(float(np.median(hh[i:i+k])),2),[[round(a*10),round(e*10)] for a,e in substring(g,S[i],S[i+k-1]).simplify(.3).coords]))
        i+=k
N.sort(key=lambda t:-t[0]);print('chybi v oblasti',vs,'m, u domu s korytem',sum(t[0] for t in N),len(N))
for t in N[:20]:print(t[0],t[1],t[2][0],t[2][-1])
json.dump(dict(o=O,n=[sum(t[2],[]) for t in N]),open('tok/pot.json','w'),separators=(',',':'))
Q=[]
for k,(c,w,tu,l) in enumerate(W):
    if tu or c=='river' or len(l)<6:continue
    g=LineString([(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)])
    Q+=[dn(ts,su,g.interpolate(s)) for s in np.arange(0,g.length,10)]
Q=np.array(Q);print('vzdalenost od ZABAGED p50/75/90 (jen <12):',np.percentile(Q[Q<12],[50,75,90]),(Q<12).mean())
