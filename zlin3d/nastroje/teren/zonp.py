import numpy as np,json,base64,sys
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';F=S+(sys.argv[1] if len(sys.argv)>1 else 'zonm');h=np.concatenate([np.frombuffer(base64.b64decode(json.loads(open(F+f'.{q}').read()[5:])),'<i2') for q in range(int(open(S+'zq.n').read()))])/100.
p=np.load(S+'t5/zonp.npy');G=np.load(S+'t5/Gz.npy');y=G[p[:,0],p[:,1]];e=h-y;print(len(e),'bodů; |odchylka| p50/90/97/99',np.percentile(abs(e),[50,90,97,99]).round(3),'>15 cm',(abs(e)>.15).mean().round(4),'>30 cm',(abs(e)>.3).mean().round(4))
E=np.zeros(G.shape,'f4');E[p[:,0],p[:,1]]=e;np.save(S+'t5/zone.npy',E)
l,n=nd.label(nd.binary_dilation(abs(E)>.15,iterations=2));a=np.bincount(l.ravel(),(abs(E)>.15).ravel());s=np.bincount(l.ravel(),(abs(E)*(abs(E)>.15)).ravel());a[0]=s[0]=0;o=nd.find_objects(l)
print('míst',(a>=4).sum());k=np.argsort(-s)[:40];print([(int(np.mean([o[q-1][1].start,o[q-1][1].stop])*2-7250),int(np.mean([o[q-1][0].start,o[q-1][0].stop])*2-6800),int(a[q]*4),round(float(s[q]/max(a[q],1)),2)) for q in k])
