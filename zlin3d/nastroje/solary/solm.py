# ručně odečtené panely (z výřezu zv.py) + oprava barev střech odečtených ve stínu
import json,math
Z='/home/user/Claud/zlin3d/';f=Z+'zlin_doplnky.json';J=json.load(open(f));P=J['p']
def ad(L,h,ang,ex=0,ez=0):
    n=0
    for x,z,w,hh,fl in L:
        X,Y=x-.13*h+ex,z-.065*h+ez
        if any(abs(o[0]/10-X)<max(1,o[2]/20) and abs(o[1]/10-Y)<max(.6,o[3]/20) for o in P0):continue
        P.append([round(X*10),round(Y*10),round(w*10),round(hh*10),round(ang*10)%3600,fl]);n+=1
    print(n,'z',len(L))
P[:]=[o for o in P if not(556<o[0]/10<572 and 126<o[1]/10<142)]
P0=list(P)
ad([(437,171.7,17.3,6,0),(430.4,168,4,1.7,0)],3.9,-1.5)
ad([(488,-127.6,16.7,1.2,1),(489.4,-120.9,19.3,1.2,1),(487.2,-124.4,2.1,1.1,1),(486.4,-122.6,4.1,1.1,1),(501.9,-128.4,4.1,1.2,1),(503.1,-126.9,1.9,1.2,1),(502.2,-124.9,4.2,1.2,1),(503.1,-123.2,1.9,1.2,1),(503.1,-121.6,1.9,1.2,1),(501.2,-119.6,6.5,1.2,1),(501.4,-117.8,6.5,1.2,1)],16.3,-2.9,.6,-2.)
t=lambda px,py,w:(564+(px-336)/14,135+(py-1012)/14,w/14,1.2,1)
ad([t(312,919,139),t(312,942,139),t(325,965,115),t(312,992,139),t(268,1016,50),t(350,1016,76),t(268,1040,50),t(350,1040,76),t(330,1065,26)],9,0,2.1,.9)
json.dump(J,open(f,'w'),separators=(',',':'),ensure_ascii=False)
def stin(r,g,b):
    l=.3*r+.59*g+.11*b;return l<64 and b-r>13 and b>g+5
k=0
for fn in('zlin_domy.json','zlin_doplnky.json','zlin_zapad.json'):
    J=json.load(open(Z+fn));m=0
    def fx(c):return [min(255,round(c[0]*2.35)),min(255,round(c[1]*1.95)),min(255,round(c[2]*1.6))]
    for e in J['n']:
        for q in range(4,len(e)):
            v=e[q]
            if isinstance(v,str) and len(v)==6:
                c=[int(v[a:a+2],16) for a in(0,2,4)]
                if stin(*c):e[q]='%02x%02x%02x'%tuple(fx(c));m+=1
    for key in('r',):
        R=J.get(key)
        if fn=='zlin_doplnky.json':
            for a in range(0,len(R),4):
                if stin(*R[a+1:a+4]):R[a+1:a+4]=fx(R[a+1:a+4]);m+=1
    print(fn,m,'z',len(J['n']))
    if m:json.dump(J,open(Z+fn,'w'),separators=(',',':'),ensure_ascii=False)
