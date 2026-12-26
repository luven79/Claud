import numpy as np
from scipy.spatial import cKDTree
def seg(RD,CL):
    G=[]
    for n,r in enumerate(RD):
        if r[1] not in CL or r[6]:continue
        l=np.array(r[4],float).reshape(-1,2);w=(r[2] or 6)/2;s=0
        for a,b in zip(l,l[1:]):
            L=np.hypot(*(b-a))
            if L>.05:G.append((n,a[0],a[1],(b[0]-a[0])/L,(b[1]-a[1])/L,L,s,w));s+=L
    G=np.array(G)
    def near(x,z):
        t=(x-G[:,1])*G[:,3]+(z-G[:,2])*G[:,4];tt=np.clip(t,0,G[:,5]);d=np.hypot(G[:,1]+tt*G[:,3]-x,G[:,2]+tt*G[:,4]-z)-G[:,7];j=int(np.argmin(d))
        if d[j]>5:return None
        g=G[j];return int(g[0]),g[3],g[4],-(x-g[1])*g[4]+(z-g[2])*g[3],g[6]+t[j],g[7]
    return G,near
