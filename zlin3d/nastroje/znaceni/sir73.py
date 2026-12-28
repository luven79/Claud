import numpy as np
O=np.load('cary73.npy');P=np.load('cary73p.npy');OF=np.arange(-1.5,1.51,.125)
def sirka(p):
    f=np.interp(np.arange(-1.5,1.501,.0125),OF,p);x=np.arange(-1.5,1.501,.0125);m=np.abs(x)<=.42;c=np.flatnonzero(m)[f[m].argmax()];a=np.median(f[(x>x[c]-1)&(x<x[c]-.5)]) if x[c]>-1 else f[0];b=np.median(f[(x<x[c]+1)&(x>x[c]+.5)]);h=(f[c]+max(a,b))/2
    l=c
    while l>0 and f[l]>h:l-=1
    r=c
    while r<len(f)-1 and f[r]>h:r+=1
    return (r-l)*.0125,f[c]-a,f[c]-b
W=np.array([sirka(p) for p in P]);np.save('cary73w.npy',W)
if __name__=='__main__':
    for i in(6150,2367,2782,3203,7560,3200,4156,4894,940,8547,4093,7199,6076,6077,6078,6079,237,239,201,217,263,306,309,325):
        k=np.flatnonzero(O[:,0]==i)
        if len(k):print(i,'k',O[k[0],2].round(1),'šířka',W[k[0]].round(2))
    g=O[:,2]>28;print('dobré: šířka',np.percentile(W[g,0],[5,25,50,75,95]).round(2));g=(O[:,2]<18)&(O[:,2]>6)&(O[:,1]>8);print('slabé: šířka',np.percentile(W[g,0],[5,25,50,75,95]).round(2))
