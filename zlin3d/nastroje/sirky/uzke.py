"""Ulice nakreslené užší, než je asfalt: podél kraje vozovky pokračuje asfalt (třída 11) aspoň 25 m a nic jiného tam není."""
import json,math,numpy as np
from PIL import Image,ImageDraw
import autg_f as g
Z='/home/user/Claud/zlin3d/';T=np.concatenate([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))],1)
C=json.loads(json.loads(open('cst.txt').read()[5:]));S=json.load(open(Z+'zlin_sirky.json'));Q=json.load(open(Z+'zlin.json'));K=2
im=Image.new('L',(5625*K,5000*K));d=ImageDraw.Draw(im);P=lambda l:[((x+7250)/2*K,(z+6800)/2*K) for x,z in zip(l[::2],l[1::2])]
RD=[p for p in C if p[1] in('primary','secondary','tertiary','residential','unclassified','motorway')]
for r in S['av']:d.polygon(P(r[1]),fill=2)
for q in S['pp']:d.polygon(P(q[1]),fill=2)
for b in Q['b']:d.polygon(P(b[4][0]),fill=2)
M=np.asarray(im)
def smp(A,k,x,z):return A[np.clip(((z+6800)/2*k).astype(int),0,A.shape[0]-1),np.clip(((x+7250)/2*k).astype(int),0,A.shape[1]-1)]
# mřížka vozovek po 1 m s číslem cesty
R=Image.new('I',(5625*K,5000*K));dr=ImageDraw.Draw(R)
for n,p in enumerate(C):
    if p[1]!='rail' and p[2]>2.6:dr.line(P(p[4]),fill=n+1,width=max(1,round(p[2])),joint='curve')
R=np.asarray(R);O=[]
for p in RD:
    q=np.array(p[4],'f8').reshape(-1,2);D=np.hypot(*np.diff(q,axis=0).T);
    if p[6] or D.sum()<12:continue
    s=np.r_[0,np.cumsum(D)];t=np.arange(1,s[-1],2.);x=np.interp(t,s,q[:,0]);z=np.interp(t,s,q[:,1]);j=np.clip(np.searchsorted(s,t)-1,0,len(D)-1);u=np.diff(q,axis=0)[j]/np.maximum(D[j],.01)[:,None]
    for sd in(-1,1):
        n=np.c_[-u[:,1],u[:,0]]*sd;ok=np.ones(len(t),bool);W=np.zeros(len(t))
        for o in(1.2,2.2,3.2,4.2,5.2,6.2):
            X=x+n[:,0]*(p[2]/2+o);Y=z+n[:,1]*(p[2]/2+o);ok&=(smp(T,1,X,Y)==11)&(smp(M,K,X,Y)==0)&(smp(R,K,X,Y)==0);W+=ok
        a=0
        while a<len(t):
            if W[a]<1:a+=1;continue
            b=a
            while b<len(t) and (W[b]>=1 or b+1<len(t) and W[b+1]>=1):b+=1
            if (b-a)*2>=16:m=(a+b)//2;O.append((float(np.median(W[a:b])),(b-a)*2,p[0],p[1],p[3],p[2],sd,x[m],z[m],n[m,0],n[m,1],t[a],t[b-1]))
            a=b
O.sort(key=lambda o:-o[1]*min(o[0],3));print(len(O),'délka',sum(o[1] for o in O));json.dump(O,open('uzke.json','w'),default=float)
for o in O[:60]:print(o[2],o[3][:6],o[4],'š',o[5],'str',o[6],'+',o[0],'dl',o[1],round(o[7]),round(o[8]))
