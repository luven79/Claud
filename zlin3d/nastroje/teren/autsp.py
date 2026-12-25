import json,sys,numpy as np,math
S='/tmp/claude-0/s/296628641854/scratchpad/';J=json.loads(json.loads(open(S+sys.argv[1]).read()[5:]))
ns={};exec(open(S+'chst0.py').read(),ns);print([k for k in ns if k[0]!='_'][:20])
a=np.array(J['a'],float);h=a[:,3:]/100;p=(h[:,0]+h[:,1]-h[:,2]-h[:,3])/2/3.2;r=(h[:,0]+h[:,3]-h[:,1]-h[:,2])/2/1.6;tw=abs(h[:,0]+h[:,2]-h[:,1]-h[:,3])/2;sl=np.hypot(p,r)
print(len(a),'aut sklon % p50/90/97/99',np.round(np.percentile(sl,[50,90,97,99])*100,1),'kroucení cm',np.round(np.percentile(tw,[50,90,99])*100,1),'>8 %',(sl>.08).sum(),'>15 %',(sl>.15).sum())
np.save(S+'auts_sl.npy',np.c_[a[:,0]/10,a[:,1]/10,a[:,2],sl,tw])
R=[]
for i,q,P in J['k']:
    P=np.array(P,float).reshape(-1,3)
    if len(P)<12:continue
    x,z,y=P.T;y=y/100;G={(int(u),int(v)):w for u,v,w in zip(x,z,y)};c=[]
    for (u,v),w in G.items():
        for d in((4,0),(0,4)):
            if (u+d[0],v+d[1]) in G and (u-d[0],v-d[1]) in G:c.append(abs(G[(u+d[0],v+d[1])]+G[(u-d[0],v-d[1])]-2*w)/2)
    A=np.c_[x-x.mean(),z-z.mean(),np.ones(len(x))];k=np.linalg.lstsq(A,y,rcond=None)[0];e=abs(y-A@k)
    if c:R.append((i,round(x.mean()),round(z.mean()),len(P)*4,round(100*math.hypot(k[0],k[1]),1),round(100*float(np.percentile(c,95)),1),round(100*float(e.max()),0)))
R=np.array(R);print(len(R),'parkovišť; prohnutí na 8 m cm p50/90/97',np.percentile(R[:,5],[50,90,97]),'>8 cm',(R[:,5]>8).sum(),'sklon >6 %',(R[:,4]>6).sum())
for t in R[np.argsort(-R[:,5]*np.sqrt(R[:,3]))][:40]:print(*t)
