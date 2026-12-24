import json,numpy as np,sys
exec(open('zarov.py').read().split("AZ=")[0])
N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n']
for i in map(int,sys.argv[-1].split(',')):
    q=N[i-14730];p=np.array(q[0]).reshape(-1,2)/10;c=p.mean(0);e=np.diff(np.vstack([p,p[:1]]),axis=0);j=np.argmax(np.hypot(*e.T));u=e[j]/np.hypot(*e[j]);v=np.array([-u[1],u[0]])
    o,x0,z0=dsmwin(*c,40);T=[]
    w=(p-c)@v;s=(p-c)@u
    for d in np.arange(w.min()-3,w.max()+3.1,1):
        r=[]
        for t in np.linspace(s.min()*.5,s.max()*.5,7):
            x,z=c+u*t+v*d;r.append(o[int(z-z0+.35),int(x-x0-.75)]-(G[int((z+6800)/2),int((x+3500)/2)]-224.44))
        T.append(f'{np.median(r):.1f}')
    print(i,'t',q[2],'y',q[3]/10,'k',q[4],'šířka %.1f'%(w.max()-w.min()),'terén %.1f'%(G[int((c[1]+6800)/2),int((c[0]+3500)/2)]-224.44),'výšky nad terénem napříč:',' '.join(T))
