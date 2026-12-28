"""stíny vedené jako auta: tmavý jednolitý obdélník, bez světlých skel a lesku"""
import numpy as np,json,pickle
import osy73m as M
M.init();A=np.array(json.load(open('zaloha75/zlin_auta.json'))['a'],float).reshape(-1,4);D=pickle.load(open('ps3.pkl','rb'));n=len(A)
x,z,t=A[:,0]/10,A[:,1]/10,np.radians(A[:,2]);s=D['sn'];r=D['R'][D['j']];x=np.where(s,r[:,0],x);z=np.where(s,r[:,1],z);t=np.where(s,np.radians(r[:,2]),t)
c,sn=np.cos(t),np.sin(t);U,V=np.meshgrid(np.arange(-2,2.01,.25),np.arange(-.75,.76,.25));u,v=U.ravel(),V.ravel()
def L(du,dv):
    a=u+du;b=v+dv;C=M.smp(x[:,None]+c[:,None]*a-sn[:,None]*b,z[:,None]+sn[:,None]*a+c[:,None]*b);return C
C=L(0,0);l=C.mean(2);sat=(C.max(2)-C.min(2)).mean(1)
o=[L(0,q).mean(2) for q in(-2.,2.)];b=np.nanmedian(np.concatenate(o,1),1)
hi=np.nanpercentile(l,95,axis=1);md=np.nanmedian(l,1);sd=np.nanstd(l,1);lo=np.nanpercentile(l,10,axis=1)
sv=[np.nanpercentile(q,80,axis=1) for q in o]
print(np.percentile(hi,[1,5,10,25,50]),np.percentile(sd,[1,5,10,25,50]),np.percentile(b,[5,25,50]))
rz=np.load('ps5t.npy') if 0 else None
okol=np.maximum(*sv)
m=(~D['dl'])&(okol>95)&(hi<.62*okol)&(sd<13);print('kandidati',m.sum(),np.histogram((A[m,2]%180),bins=np.arange(0,181,20))[0],'vsech',np.histogram(A[:,2]%180,bins=np.arange(0,181,20))[0])
np.save('ps5.npy',np.flatnonzero(m));pickle.dump((hi,sd,okol,md),open('ps5.pkl','wb'))
import ps4;ps4.listy(np.flatnonzero(m).tolist(),'qT',0)
