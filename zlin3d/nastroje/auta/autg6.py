import re,sys
import numpy as np,json
S=lambda t:list(map(int,t.split()))
v=np.load('autvs3.npy');r=np.load('autpr.npy');A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
v1=np.load('autvs.npy');v1=v1[np.argsort(v1[:,0])];v2=np.load('autvs2.npy');s1=np.load('slabe.npy');s2=np.load('slabe2.npy')
k2=S(re.search(r'K="""(.*?)"""',open('autzap2.py').read(),re.S)[1])
zn={tuple(v1[s1[n],1:6].round(4)) for n in k2}|{tuple(v2[i,1:6].round(4)) for i in s2}
zn=np.array([tuple(q.round(4)) in zn for q in v[:,1:6]]);print('ověřených dřív',zn.sum())
for nm in('ak','al','am'):zn[np.load(nm+'.npy')[:280]]=1
np.save('autzn.npy',zn);L=np.flatnonzero(~zn&(r<.47));print(len(L));q=np.c_[A[:,0]/10,A[:,1]/10,A[:,2]];L=L[np.lexsort((q[L,1]//250,q[L,0]//250))];np.save('an.npy',L);json.dump(0,open('x.json','w'))
s=open('autg3.py').read();i=s.index('A=np.array(json');j=s.index("L=v[:,0].astype(int)");k=s.index('\n',j);exec((s[:i]+"q=v[:,2:5];L=np.load('an.npy')"+s[k:]).replace('ai{p','an{p'))
