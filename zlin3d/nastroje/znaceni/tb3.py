"""čáry T. Bati: zpřesněná odchylka a seznam skutečných úseků (s od–do)"""
import numpy as np
from scipy.ndimage import median_filter,uniform_filter1d
Zf=np.load('tb2.npz');C,S,oo=Zf['C'],Zf['S'],Zf['oo']
UZ=dict(C=[(494,1),(520,.6),(545,.1),(600,.1),(616,.3),(700,.4),(744,.2),(790,.3),(822,0),(860,.3),(914,.7),(945,.7),(1040,.6),(1120,.6),(1148,.6),(1200,.3),(1234,.1),(1300,.1),(1385,.3),(1422,.7),(1470,1.2),(1500,1.1),(1620,1.),(1671,.3),(1698,.2),(1740,.5),(1818,.2),(1900,.1),(1950,0),(2058,0),(2096,-2.7),(2140,-3.1)],
 N=[(494,-2.4),(530,-2.8),(560,-3),(700,-2.8),(744,-2.7),(765,-2.8),(822,-2.8),(914,-2.4),(945,-2.4),(1040,-2.4),(1120,-2.5),(1150,-2.9),(1190,-3.1),(1240,-3.1),(1385,-3),(1422,-2.4),(1486,-2),(1600,-2),(1671,-2.6),(1698,-2.8),(1760,-2.7),(1818,-3),(1900,-3.2),(2000,-3.2),(2090,-2.8)],
 J=[(494,3.4),(525,3.4),(609,3.2),(616,3.4),(744,3.5),(765,3.5),(822,3.6),(880,3.9),(914,4),(945,4),(1100,4),(1150,3.8),(1250,3.2),(1385,3.4),(1422,4),(1486,4.4),(1600,4.3),(1671,3.6),(1698,3.4),(1740,3.8),(1818,3.5),(1900,3.2),(2000,3.3),(2090,3),(2138,3.2)],
 V=[(2060,0.1),(2138,0.)])
def cesta(k,h=.5):
    u=np.array(UZ[k],float);i=np.flatnonzero((S>=u[0,0])&(S<=u[-1,0]));b=np.interp(S[i],u[:,0],u[:,1]);of=np.arange(-h,h+.01,.1)
    V=np.stack([C[np.clip(np.round((b+q-oo[0])/.1).astype(int),0,len(oo)-1),i] for q in of]);V=np.clip(V,-.1,.5);W=uniform_filter1d(V,101,axis=1);q=of[W.argmax(0)];q=uniform_filter1d(median_filter(q,151,mode='nearest'),75,mode='nearest')
    e=b+q;j=np.clip(np.round((e-oo[0])/.1).astype(int),1,len(oo)-2);sig=(C[j-1,i]+C[j,i]+C[j+1,i])/3;return S[i],e,uniform_filter1d(sig,5),V
def useky(s,sig,t=.055,mn=1.2,mez=.5):
    m=sig>t;d=np.flatnonzero(np.diff(np.r_[0,m.astype(int),0]));R=[[s[a],s[b-1]] for a,b in zip(d[::2],d[1::2])];o=[]
    for r in R:
        if o and r[0]-o[-1][1]<mez:o[-1][1]=r[1]
        else:o.append(r)
    return [r for r in o if r[1]-r[0]>mn]
if __name__=='__main__':
    for k in 'NJV':
        s,e,g,_=cesta(k);print(k,' '.join(f'{a:.0f}-{b:.0f}' for a,b in useky(s,g)))
    s,e,g,_=cesta('C');print('C',' '.join(f'{a:.0f}-{b:.0f}' for a,b in useky(s,g,mn=5)));print([(int(a),round(float(np.interp(a,s,e)),2)) for a in range(500,2130,50)])
