# točna trolejbusů Jižní Svahy (Podlesí): nástupiště a značení podle ortofota; lze spouštět opakovaně
import json,numpy as np
F='/home/user/Claud/zlin3d/';S=json.load(open(F+'zlin_sirky.json'));Z=json.load(open(F+'zlin_znaceni.json'))
T=lambda a,b:np.array([526+a/12,-1770+b/12])
r=lambda P:[round(float(v),2) for p in P for v in p]
isl=[T(*p) for p in((186,248),(204,244),(232,262),(762,582),(790,604),(792,618),(782,629),(766,626),(735,606),(200,284),(184,270))]
red1=[T(*p) for p in((214,257),(218,250),(757,575),(753,582))]
red2=[T(*p) for p in((170,352),(174,346),(706,668),(702,674))]
C0='#7b7670';CR='#74463f'
S['pl']=[e for e in S['pl'] if e[0] not in(C0,CR,'#94897f','#9a6a60')]+[[C0,r(isl),.1]]+[[CR,r(red1),.112]]
json.dump(S,open(F+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False)
def moje(e):
    q=np.cumsum(np.array(e[1:],float).reshape(-1,2),0)/20;return ((q[:,0]>536)&(q[:,0]<592)&(q[:,1]>-1753)&(q[:,1]<-1711)).all()
n=len(Z['l']);Z['l']=[e for e in Z['l'] if not moje(e)];print('odebráno',n-len(Z['l']))
def L(w,p):
    q=np.round(np.array(p)*20).astype(int);d=np.diff(q,axis=0);Z['l'].append([w,*q[0].tolist(),*d.reshape(-1).tolist()])
for a,b,c,d in(((243,238),(775,557),(230,262),(762,580)),((187,328),(718,650),(172,350),(703,672))):
    A=lambda t:T(*(np.array(a)+(np.array(b)-a)*t));B=lambda t:T(*(np.array(c)+(np.array(d)-c)*t))
    L(12,[A(0),A(1),B(1),B(0),A(0)])
    for t in(.05,.31,.38,.95):L(12,[A(t),B(t)])
    def zig(t0,t1,n):L(12,[(A if i%2==0 else B)(t0+(t1-t0)*i/n) for i in range(n+1)])
    zig(.05,.31,7);zig(.38,.95,15)
json.dump(Z,open(F+'zlin_znaceni.json','w'),separators=(',',':'),ensure_ascii=False);print(len(Z['l']))
