import json,numpy as np
exec(open('tok/por.py').read().split("R=[]\nfor k")[0])
from scipy.ndimage import map_coordinates as mc
G=np.load('t5/Gz.npy',mmap_mode='r')
def dmr(x,z):
    x=np.asarray(x)-.75;z=np.asarray(z)+.35
    return mc(G,[(z+6800)/2,(x+7250)/2],order=1,mode='nearest') if 0 else mc(np.asarray(G[max(0,int((z.min()+6800)/2)-3):int((z.max()+6800)/2)+4,max(0,int((x.min()+7250)/2)-3):int((x.max()+7250)/2)+4]),[(z+6800)/2-max(0,int((z.min()+6800)/2)-3),(x+7250)/2-max(0,int((x.min()+7250)/2)-3)],order=1,mode='nearest')
def kory(g,step=4):
    """hloubka koryta v laseru podle osy: okraj 7-10 m od osy minus minimum do 5 m"""
    n=max(2,int(g.length/step)+1);S=np.linspace(0,g.length,n);P=np.array([g.interpolate(s).coords[0] for s in S]);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;N=np.stack([-d[:,1],d[:,0]],1)
    o=np.arange(-10,10.1,1);X=P[:,0,None]+N[:,0,None]*o;Z=P[:,1,None]+N[:,1,None]*o;H=dmr(X,Z)
    dn=H[:,5:16].min(1);im=H[:,5:16].argmin(1)-5
    return S,P,np.minimum(H[:,:5].max(1),H[:,16:].max(1))-dn,im
if __name__=='__main__':
    R=[]
    for k,(c,w,tu,l) in enumerate(W):
        if tu or c=='river':continue
        q=[(l[j]/10,l[j+1]/10) for j in range(0,len(l),2)]
        g=LineString(q)
        if g.length<18:continue
        S,P,h,im=kory(g);zb=np.array([dn(ts,su,Point(p)) for p in P])
        ne=(zb>12);nk=np.convolve(h<.35,np.ones(5)/5,'same')>.55
        b=ne&nk;R.append((round(b.sum()*4),k,round(g.length),round(ne.sum()*4),round(float(np.median(h[ne])),2) if ne.any() else 0,[round(v) for v in g.bounds]))
    R.sort(reverse=True);print(sum(r[0] for r in R),'m bez koryta i bez ZABAGED');print(*[r for r in R if r[0]>15],sep='\n')
