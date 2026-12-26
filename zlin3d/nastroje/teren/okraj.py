import json,numpy as np
from scipy import ndimage as nd
G=np.load('t5/G0.npy',mmap_mode='r');J=json.loads(json.loads(open('t.out').read().strip()[5:]));T=[]
from chst0 import dsm
for x0,z0,x1,z1,L in J:
    a=np.array(L,float);x,z,i,o=a[:,0],a[:,1],a[:,2]/100,a[:,3]/100;I=slice(int((x0+7250)//2)-5,int((x1+7250)//2)+6);K=slice(int((z0+6800)//2)-5,int((z1+6800)//2)+6);g=nd.map_coordinates(np.asarray(G[K,I],float),[(z+6800)/2-.5-K.start,(x+7250)/2-.5-I.start],order=1)
    m=abs(i-o)>.15;print((x0,z0,x1,z1),'okraj',len(a),'schod',m.sum(),'max',abs(i-o).max().round(2),'| uvnitř-laser',np.percentile(abs(i-g)[m],[50,90]).round(2) if m.any() else '','venku-laser',np.percentile(abs(o-g)[m],[50,90]).round(2) if m.any() else '')
    for nm,s in(('S',z==z0),('J',z==z1),('Z',x==x0),('V',x==x1)):
        k=np.flatnonzero(s&m)
        if len(k):
            v=x if nm in'SJ' else z;d=dsm(x[k],z[k]);print('  ',nm,[(int(v[q]),round(i[q],1),round(o[q],1),round(g[q],1),round(float(e),1)) for q,e in list(zip(k,d))[::max(1,len(k)//10)]])
