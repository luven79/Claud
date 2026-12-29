"""hlad.py [zapis] – výška hladiny Dřevnice z laseru po 10 m (po proudu jen klesá, skoky na jezech); klíče rh a jz v zlin_sirky.json"""
import json,numpy as np,sys
from shapely.geometry import Point,LineString
S='/tmp/claude-0/s/296628641854/scratchpad/'
R=np.load(S+'reka84/sir.npy');J=json.load(open(S+'reka84/jezy.json'));G=np.load(S+'t5/Gz.npy',mmap_mode='r')
def g(x,z):
    a=(z+6800)/2;b=(x+7250)/2;i=np.clip(a.astype(int),0,4998);j=np.clip(b.astype(int),0,5623);u=a-i;v=b-j;return G[i,j]*(1-u)*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j]*u*(1-v)+G[i+1,j+1]*u*v
x=R[:,1:3];d=np.gradient(x,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0]]
a=np.where(R[:,4]>0,R[:,11],-4);b=np.where(R[:,4]>0,R[:,12],4);h=[]
for k in range(len(R)):
    t=np.linspace(a[k]+.2*(b[k]-a[k]),b[k]-.2*(b[k]-a[k]),9);h.append(np.median(g(x[k,0]+n[k,0]*t,x[k,1]+n[k,1]*t)))
h=np.array(h);s=np.arange(len(h))*10.
def pava(y):   # nerostoucí
    v=[];w=[]
    for q in y:
        v.append(q);w.append(1)
        while len(v)>1 and v[-2]<v[-1]:
            q2=(v[-2]*w[-2]+v[-1]*w[-1])/(w[-2]+w[-1]);w[-2]+=w[-1];v[-2]=q2;v.pop();w.pop()
    return np.repeat(v,w)
Y=pava(np.array([np.median(h[max(0,k-1):k+2]) for k in range(len(h))]))
print('odchylka od laseru',np.round(np.percentile(np.abs(Y-h),[50,90,99,100]),2),'spád celkem',Y[0]-Y[-1])
JZ=[]
L=LineString(x)
for e in J:
    m=Point((e[0]+e[2])/2,(e[1]+e[3])/2)
    if L.distance(m)>9:JZ.append([*e,None,None]);continue
    q=L.project(m);sx=np.interp(q,np.r_[0,np.cumsum(np.hypot(*np.diff(x,axis=0).T))],np.arange(len(x)))
    up=[k for k in range(len(x)) if -3.6<k-sx<-.9];dn=[k for k in range(len(x)) if 1.1<k-sx<4.1]
    yu=float(np.median(h[up]));yd=float(np.median(h[dn]));print([round(v) for v in m.coords[0]],'nad',round(yu,2),'pod',round(yd,2),'spád',round(yu-yd,2),np.round(h[up[0]:dn[-1]+1],1));JZ.append([*e,round(yu,2),round(yd,2)])
rh=np.round(np.c_[x*10,Y*100]).astype(int).ravel().tolist()
if 'zapis' in sys.argv:
    p='/home/user/Claud/zlin3d/zlin_sirky.json';D=json.load(open(p));D['rh']=rh;D['jz']=JZ;json.dump(D,open(p,'w'),separators=(',',':'),ensure_ascii=False);print('zapsáno',len(rh)//3,len(JZ))
