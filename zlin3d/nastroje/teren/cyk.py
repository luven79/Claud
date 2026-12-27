import sys;sys.path.insert(0,'.')
from jemd import get
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
A={}
for l in('dmr5g','dmp1g','dmp'):A[l]=get(288,-489,62,.5,l);np.save(f'cyk_{l}.npy',A[l])
P=np.array([[222,-469.5],[229.8,-470.2],[237.6,-471.6],[245.3,-472.8],[253.1,-475.8],[260.9,-479.4],[267.6,-481.7],[275.3,-483.6],[283.1,-485.8],[287.6,-487.6],[294.5,-489.5],[301.4,-490.9],[306.4,-495],[312,-498.3],[317.6,-501.3],[324.2,-503.6],[332,-505.6],[339.8,-506.9],[346.4,-508.7]])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,s[-1],4);X=np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])];T=np.gradient(X,axis=0);T/=np.hypot(*T.T)[:,None];N=np.c_[-T[:,1],T[:,0]]
off=[-6,-4,-3,-2,-1,0,1,2,3,4,6]
for l in('dmr5g','dmp'):
    print(l,off)
    for q,n,tt in zip(X,N,t):
        p=q+n*np.array(off)[:,None];h=map_coordinates(A[l],[(p[:,1]+489+62)/.5-.5,(p[:,0]-288+62)/.5-.5],order=1);print(int(tt),q.round(0).tolist(),h.round(1).tolist())
