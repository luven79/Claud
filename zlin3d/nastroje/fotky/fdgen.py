import json,re,numpy as np
P='/tmp/claude-0/s/296628641854/scratchpad/'
N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n'];W={(w[0],w[1]):w for w in json.load(open(P+'foto/pruceli.json'))}
G=np.load(P+'dmr2.npy',mmap_mode='r');gy=lambda x,z:float(G[int((z+6800)/2),int((x+3500)/2)])-224.44
out={};cur=None;L=open(P+'fd.txt').read().split('\n');k=0
while k<len(L):
    l=L[k];k+=1
    if l.startswith('H '):
        f=l.split();i=int(f[1]);cur={'w':f[2]};out[i-14730]=cur
        if f[3]!='-':cur['r']=f[3]
        cur['b']=int(f[4]=='b')
        for o in f[5:]:
            if o[0]=='t':cur['t']=int(o[1:])
            if o[0]=='k':cur['k']=float('0'+o[1:])
            if o[0]=='H':cur['H']=float(o[1:])
        cur['e']={};q9=N[i-14730];cur['_d']=0 if cur.get('t',q9[2])==1 else .45*2*cur.get('k',q9[4])+.15
        r=N[i-14730][0];pts=np.array(r).reshape(-1,2)/10;g0=np.mean([gy(*p) for p in pts]);cur['_H']=cur.get('H') or N[i-14730][3]/10-g0
    elif l.startswith('E '):
        _,e,c,*mm=l.split();e=int(e);c=c.split(',');it=L[k];k+=1;c0=pts[e];c1=pts[(e+1)%len(pts)];Lg=float(np.hypot(*(c1-c0)));sg=np.sign(np.sum(pts[:,0]*np.roll(pts[:,1],-1)-np.roll(pts[:,0],-1)*pts[:,1]));flip=sg>0;A,B=(c1,c0) if flip else (c0,c1);H=cur['_H']
        px=30.14
        if c[0]=='?':c[0]=float(c[3])-Lg*px
        if c[3]=='?':c[3]=float(c[0])+Lg*px
        xl,xr=float(c[0]),float(c[3]);bl,br=float(c[2]),float(c[5]);gm=c[1]=='-';el,er=(0,0) if gm else (float(c[1]),float(c[4]))
        sc=Lg/(xr-xl);ga=(gy(*A)+gy(*B))/2;ytop=ga*0+H
        hf=None
        if not gm:hf=((bl-el)+(br-er))/2*sc
        # H = výška okapu nad průměrným terénem domu; u stěny počítej s místním terénem
        dp=cur['_d'];Hl=H+np.mean([gy(*p) for p in pts])-ga-dp
        if hf:print(f'{i}_{e} okap: fotka {hf:.1f} laser {Hl:.1f}',end='  !!\n' if abs(hf-Hl)>.25*Hl else '\n')
        if mm and not gm:bl=el+Hl/sc;br=er+Hl/sc
        X=lambda x:round((x-xl)*sc,2)
        def Y(x,y):
            f=(x-xl)/(xr-xl)
            if gm:return round(dp+Hl-((bl+(br-bl)*f)-y)*sc,2)
            t0=el+(er-el)*f;t1=bl+(br-bl)*f;return round(dp+(y-t0)/(t1-t0)*Hl,2)
        J=[]
        for q in filter(None,it.split(';')):
            f=q.split();ty=f[0]
            if ty=='c':J.append(['c',X(float(f[1])),Y(float(f[1]),float(f[2])),round(float(f[3])*sc,2)]);continue
            if ty=='G':x0,x1=float(f[1]),float(f[2]);J.append(['G',X(x0),X(x1),Y((x0+x1)/2,float(f[3]))]);continue
            x0,y0,x1,y1=map(float,f[1:5]);xm=(x0+x1)/2
            if ty in 'qb' and x1-x0>(xr-xl)*.6 or ty=='q' and x1-x0>150: d0=(Y(x0,y0)+Y(x1,y0))/2;d1=(Y(x0,y1)+Y(x1,y1))/2
            else:d0,d1=Y(xm,y0),Y(xm,y1)
            if ty=='q' and gm is False and y1>=max(bl,br)-1:d1=Hl+dp+1.2
            J.append([ty,round(max(.03,X(x0)),2) if ty!='b' else X(x0),round(min(Lg-.03,X(x1)),2) if ty!='b' else X(x1),round(d0,2),round(d1,2)]+f[5:])
        cur['e'][e]=[int(flip),J]
for c in out.values():c.pop('_H');c.pop('_d')
json.dump(out,open(P+'fotod.json','w'),ensure_ascii=False,separators=(',',':'));print(len(out),'domů',sum(len(c['e']) for c in out.values()),'stěn',len(open(P+'fotod.json').read()))
