import numpy as np;from PIL import Image
from scipy import ndimage as N
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
d=np.array(Image.open(Z+'zlin_stromy.png').convert('RGB')).reshape(-1);n=len(d)//6;b=d[:n*6].reshape(-1,6).astype(int);b=b[b[:,:5].any(1)]
x=((b[:,0]<<6)|(b[:,1]>>2))/2-3500;z=(((b[:,1]&3)<<13)|(b[:,2]<<5)|(b[:,3]>>3))/2-6800;h=(((b[:,3]&7)<<3)|(b[:,4]>>5))*.6;r=1+((b[:,4]>>1)&15)*.45
L=np.array(Image.open(Z+'zlin_lesy.png'));H=np.load(S+'h2m.npy');O=np.load(S+'o2m.npy').astype(int)
fl=lambda X,Y:L[np.clip(((Y+6800)/10).astype(int),0,999),np.clip(((X+3500)/10).astype(int),0,749)]>0
f=fl(x,z);print('stromu',len(x),'v lese',f.sum(),'mimo',(~f).sum(),H.shape)
g=(2*O[:,:,1]-O[:,:,0]-O[:,:,2])>8
hh,ww=H.shape;yy,xx=np.mgrid[0:hh,0:ww];LL=fl(xx*2-3500+1,yy*2-6800+1)
m=(H>3.5)&g&~LL;m=N.binary_opening(m,iterations=1)
T=np.zeros(H.shape,bool);T[np.clip(((z+6800)/2).astype(int),0,hh-1),np.clip(((x+3500)/2).astype(int),0,ww-1)]=1
D=N.distance_transform_edt(~T)*2
mi=m&(D>7);print('zelen mimo les ha',m.sum()*4/1e4,'bez stromu do 7 m ha',mi.sum()*4/1e4)
np.save(S+'strmi.npy',mi)
