"""bat73.py – třída T. Bati u náměstí (x −100 až 265) ručně podle ortofota: druhý přechod, příčné čáry, šipky, nápisy BUS. Spouští se po car73u.py zapis."""
import json,math,numpy as np
F='/home/user/Claud/zlin3d/zlin_znaceni.json';N=json.load(open(F))
def body(l):
    x,z=l[1]/20,l[2]/20;P=[(x,z)]
    for k in range(3,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
    return P
def pryc(x0,z0,x1,z1,mn=0,mx=99):   # celé čáry uvnitř obdélníku
    n=len(N['l']);N['l']=[l for l in N['l'] if not(all(x0<=a<=x1 and z0<=b<=z1 for a,b in body(l)) and mn<=sum(math.dist(p,q) for p,q in zip(body(l),body(l)[1:]))<=mx)];return n-len(N['l'])
def cara(w,*P):q=np.round(np.array(P,float).reshape(-1,2)*20).astype(int);N['l'].append([int(round(w*200)),int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
def plna(x,z,L,w,a=0):N['r']+=[round(x*20),round(z*20),round(L*20),round(w*200),round(a*1000)]
def sipka(x,z,s,L=4.6):   # s=-1 na západ, +1 na východ; x = střed
    q=[(-L/2,-.08),(L/2-1.5,-.08),(L/2-1.5,-.3),(L/2,0),(L/2-1.5,.3),(L/2-1.5,.08),(-L/2,.08)];q=np.round(np.array([(x+s*a,z+b) for a,b in q])*20).astype(int);N['p'].append([int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
def bus(x,z,h=1.25,w=.62,m=.22,t=.07):   # čtou řidiči jedoucí na západ: písmena vršky na západ, zleva (jih) doprava (sever)
    g=lambda u,v,k:(x+h/2-v*h,z+1.5*w+m-k*(w+m)-u*w)
    for k,S in enumerate(([[(0,0),(0,1),(.8,1),(1,.88),(1,.62),(.8,.5),(0,.5)],[(.8,.5),(1,.38),(1,.12),(.8,0),(0,0)]],[[(0,1),(0,.15),(.2,0),(.8,0),(1,.15),(1,1)]],[[(1,.9),(.8,1),(.2,1),(0,.85),(0,.65),(.2,.5),(.8,.5),(1,.35),(1,.15),(.8,0),(.2,0),(0,.1)]])):
        for c in S:cara(t,[g(u,v,k) for u,v in c])
smaz=[pryc(-64.5,65.6,-34,67.2,20),pryc(-29,66.5,0,68.6,20),pryc(-40,69.5,0,71.8,30),pryc(-138,63,-67,81,60),pryc(195,71.8,262,73.7,15),pryc(-26,73.5,-20,74.6,3)];print('smazáno',smaz)
sm=[a for a in range(12)]
for i in sm:z=65.3+i*1.;plna(-89.2+(z-65.3)*.085,z,3.1,.25,-.085)
N['z']+=[round(-88.7*20),round(70.8*20),-85,round(11.5*20),round(3.1*20)]
cara(.25,-86.4,65,-85.6,76.6);cara(.25,-61.05,64.4,-61.05,70.8);cara(.25,59.6,67.4,59.65,73.7);cara(.25,59.65,75.9,59.65,77.1);cara(.25,144.7,67.4,144.7,76.7);cara(.25,259.2,77.7,259.1,84.3)
for x,z in((-52.9,66.25),(-38,66.7),(-54,70),(-38.3,70.4),(-38.3,73.9),(-23,70.75),(-23,74.15),(67.3,72.5),(67.5,75.9),(82.6,76.2),(153,68.9),(167.8,69.05),(182.3,72.25)):sipka(x,z,-1)
for x,z in((236.5,79.2),):sipka(x,z,1)
for x,z in((-44.5,66.45),(-29.3,66.85),(19.8,68.3),(44.8,68.65),(98.9,69.9)):bus(x,z)
cara(.125,145.2,70.6,165.5,70.7);cara(.125,145.2,73.9,165.6,73.65);cara(.25,159,76.65,168.3,76.75)
for q in((100.6,71,102,70.7),(103.3,70.6,104.8,70.1),(105.9,69.3,107.2,68.7),(109,72.2,111.8,73),(116.8,75.3,118.6,77),(119.6,78.4,120.6,80.6),(121,82,121.2,83.8)):cara(.125,*q)
print('z klíč',N['z'][:5],'poslední');json.dump(N,open(F,'w'),separators=(',',':'))
