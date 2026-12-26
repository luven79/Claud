import json,math,numpy as np
import autg_f as g
from PIL import Image,ImageDraw
from collections import defaultdict
RD=json.loads(json.loads(open('cst_66.txt').read()[5:]));A=np.array(json.load(open('zaloha67/auta_9895b.json'))['a'],float).reshape(-1,4)
O=json.load(open('chcar.json'));E=defaultdict(list);no=[]
for e in O:
    n,s0,s1,LT,k,pa,ka,ci=e;c=[t for t in ka if t[2]<=.2 and t[1]<.06 and abs(t[0])<=(4.7 if k>1 else 3.9)]
    if not c:no.append(e);continue
    d=min(c,key=lambda t:abs(t[0]))[0]
    if abs(d)<.2:continue
    E[n].append([s0,s1,d,k,LT])
new={};P=[]
for n,R in E.items():
    R.sort();M=[]
    for r in R:
        if M and r[0]-M[-1][1]<(30 if n==8202 else 60) and r[2]*M[-1][2]>0:M[-1][1]=r[1];M[-1][2]=max(M[-1][2],r[2],key=abs);M[-1][3]+=r[3]
        else:M.append(r[:])
    l=np.array(RD[n][4],float).reshape(-1,2);cs=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];LT=cs[-1]
    def of(s):
        v=0
        for a,b,d,*_ in M:
            t=1 if a-.5<=s<=b+.5 else max(0,1-(a-.5-s if s<a else s-b-.5)/max(4,abs(d)*2.2));t=t*t*(3-2*t);v=d*t if abs(d*t)>abs(v) else v
        return v*min(1,s/3 if s<3 else 1,(LT-s)/3 if LT-s<3 else 1)
    ss=set(cs.round(3).tolist())
    for a,b,d,*_ in M:ss|=set(np.clip(np.arange(a-11,b+11.1,2),0,LT).round(3).tolist())
    ss=sorted(ss);ss=[s for i,s in enumerate(ss) if i==0 or s-ss[i-1]>.25 or i==len(ss)-1];pt=[]
    # vyhlazené normály
    for s in ss:
        def p(s):
            k=min(max(np.searchsorted(cs,s,side='right')-1,0),len(l)-2);f=(s-cs[k])/max(cs[k+1]-cs[k],.01);return l[k]+(l[k+1]-l[k])*f
        q=p(s);v=of(s);u=p(min(s+1.5,LT))-p(max(s-1.5,0));u=u/(np.hypot(*u) or 1);pt.append((q[0]-u[1]*v,q[1]+u[0]*v))
    pt=np.array(pt);keep=[0]
    for i in range(1,len(pt)-1):
        a,b,c=pt[keep[-1]],pt[i],pt[i+1];h=c-a;L=np.hypot(*h) or 1
        if abs(h[0]*(b-a)[1]-h[1]*(b-a)[0])/L>.04 or np.hypot(*(b-a))>14:keep.append(i)
    pt=pt[keep+[len(pt)-1]];new[n]=pt.round(2).tolist()
    for r in M:P.append((n,r,l,pt,p(((r[0]+r[1])/2))))
json.dump({str(k):v for k,v in new.items()},open('chcar2.json','w'));json.dump([[p[0],p[1]] for p in P],open('chcar2p.json','w'))
print('cest',len(new),'úseků',len(P),'bez řešení',len(no),[ (e[0],int(e[1]),e[4]) for e in no if e[4]>1])
C,Rw,S=8,6,236
P=list(enumerate(P))
for pg in range(0,len(P),C*Rw):
    im=Image.new('RGB',(C*S,Rw*S))
    for j,(i,(n,r,l,pt,q)) in enumerate(P[pg:pg+C*Rw]):
        R=max(11,min(30,(r[1]-r[0])/2+6));t=g.vyr(q[0],q[1],R,S-2).point(lambda v:min(255,int((v/255)**.7*255)));d=ImageDraw.Draw(t);k=(S-2)/2/R;T=lambda a:[((x-q[0]+R)*k,(z-q[1]+R)*k) for x,z in a]
        d.line(T(l),fill=(255,40,40),width=1);w=(RD[n][2] or 2.2)/2;d.line(T(pt),fill=(40,255,60),width=1)
        u=np.gradient(pt,axis=0);u/=np.maximum(np.hypot(u[:,0],u[:,1])[:,None],.01);nn=np.c_[-u[:,1],u[:,0]]*w
        for sg in(1,-1):d.line(T(pt+nn*sg),fill=(40,200,255),width=1)
        d.rectangle((0,0,62,11),fill=(0,0,0));d.text((1,0),f'{i} #{n}',fill=(255,255,0));im.paste(t,(j%C*S,j//C*S))
    im.save(f'aq{pg//(C*Rw)}.png')
