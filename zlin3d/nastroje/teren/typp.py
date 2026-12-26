import json,sys,numpy as np
t=json.loads(open('typ.txt').read().strip()[5:]).split('|');GN=int(t[0]);x0,z0=float(t[1]),float(t[2]);T=np.array(t[3].split(','),int).reshape(-1,GN)
a=np.load(sys.argv[1]);q=a[a[:,3]>80];i=((q[:,1]-x0)//10).astype(int);j=((q[:,2]-z0)//10).astype(int);ty=T[j,i]
for c,n in enumerate(('ulice','příjezdy','chodníky')):
    m=q[:,0]==c;print(n,{int(k):int((ty[m]==k).sum()) for k in np.unique(ty[m])},'boky',int((q[m,4]!=0).sum()),'osa',int((q[m,4]==0).sum()))
# vzdálenost ke kraji buňky 10 m
fx=np.minimum((q[:,1]-x0)%10,10-(q[:,1]-x0)%10);fz=np.minimum((q[:,2]-z0)%10,10-(q[:,2]-z0)%10);d=np.minimum(fx,fz)
for k in np.unique(ty):print(int(k),'buněk typu',int((T==k).sum()),'hrboly',int((ty==k).sum()),'do 1,5 m od hranice buňky %.2f'%(d[ty==k]<=1.5).mean())
