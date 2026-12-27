import numpy as np
from scipy import ndimage as nd
d=np.load('pasD.npy');I,C,x,z,y,h,m,R,ds=d.T;g=np.r_[False,(I[:-1]==I[1:])];e=np.zeros(len(h));k=np.flatnonzero(g[1:-1]&g[2:])+1;e[k]=abs(h[k]-(h[k-1]+h[k+1])/2)*(2/ds[k])**2
ly=nd.gaussian_filter1d(y,1.,mode='nearest');ey=np.zeros(len(h));ey[k]=abs(ly[k]-(ly[k-1]+ly[k+1])/2)
mb=nd.maximum_filter1d(m,5)>0;rb=nd.maximum_filter1d(R,5)>0
for c in range(3):
    q=C==c;b=q&(e>.08);print(c,q.sum(),b.sum(),'u napojení',(b&mb&~rb).sum(),'vrácené k laseru',(b&rb).sum(),'volné',(b&~mb&~rb).sum(),'| totéž i v laseru (>.06)',(b&(ey>.06)).sum(),'podíl na délce: napojení %.2f vrácené %.2f'%((q&mb&~rb).sum()/q.sum(),(q&rb).sum()/q.sum()))
b=(C==0)&(e>.12)&~rb&(ey<.05);j=np.flatnonzero(b);print(len(j),[(int(x[i]),int(z[i]),round(e[i],2),round(ey[i],2),int(m[i])) for i in j[::max(1,len(j)//25)]])
