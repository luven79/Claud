import json,numpy as np
from shapely.geometry import LineString,Point
from scipy import ndimage as nd
M='/tmp/claude-0/s/296628641854/scratchpad/mal/'
O=json.load(open(M+'mostz.json'))
S=np.vstack([np.hstack([np.load(M+f'dsm/{i}_{j}.npy') for i in(-3,-2,-1)]) for j in(5,6,7)]).astype('f4')/100;G=(np.load(M+'dmr2.npy')-224.4413).astype('f4')
sv=lambda P:nd.map_coordinates(S,[P[...,1]+550-.5,P[...,0]+7250-.5],order=1,mode='nearest')
gv=lambda P:nd.map_coordinates(G,[(P[...,1]+550)/2-.5,(P[...,0]+7250)/2-.5],order=1,mode='nearest')
def ext(L,a):
    P=np.array(L.coords);u=P[0]-P[1];u/=np.hypot(*u);w=P[-1]-P[-2];w/=np.hypot(*w);return LineString(np.r_[[P[0]+u*a],P,[P[-1]+w*a]])
rl=lambda L:[round(v,1) for p in L.coords for v in p];out={'b':[],'l':[]}
for q in(0,6,8,10,12,14,15,17,19,20,24,23,25):
    o=O[q];r=o['r'];ax=LineString(r['L']);n=ax.length;lav=q in(0,23,25,24);Z=0 if lav else 30
    F=LineString(np.array(r['F']).reshape(-1,2));a,b=F.project(Point(ax.coords[0])),F.project(Point(ax.coords[-1]));E=ext(F,60);rev=a>b
    def at(s):
        t=(a-s) if rev else (a+s);p=E.interpolate(t+60);return np.array([p.x,p.y])
    pe=lambda t:float(np.median(gv(np.array([at(t+e) for e in(-1,0,1)]))))
    if lav:
        s1=np.arange(0,n+.01,1);P1=np.array([at(t) for t in s1]);T1=np.array([at(t+.5)-at(t-.5) for t in s1]);N1=np.c_[-T1[:,1],T1[:,0]]
        y1=sv(P1[:,None]+N1[:,None]*np.array([-.5,0,.5])[None,:,None]).max(1);g1=gv(P1);y0,y2=pe(-2)+.1,pe(n+2)+.1;v=y0+(y2-y0)*s1/n
        ok=(y1>g1+.35)&(abs(y1-v)<3);print('lávka',q,'L',round(n),'břehy',round(y0,1),round(y2,1),'laser',[(round(float(p),1)) for p in y1],'dno',round(float(g1.min()),1))
        best=(0,None);K=np.flatnonzero(ok)
        for i in K:
            for j in K[K>i+3]:
                for m in K[K>j+3]:
                    c=np.polyfit(s1[[i,j,m]]/n,y1[[i,j,m]],2)
                    if not -10<c[0]<=.3:continue
                    vv=np.polyval(c,s1/n);e=(abs(vv-y1)<.17)&ok;k=e.sum()-3*(vv[[0,-1]]>g1[[0,-1]]+2.5).sum()
                    if k>best[0]:best=(k,np.polyfit(s1[e]/n,y1[e],2))
        N=max(6,round(n/1.5));t=np.linspace(0,1,N+1)
        Y=np.polyval(best[1],t) if best[0]>=max(6,.35*n) else y0+(y2-y0)*t+.25*np.sin(np.pi*t);e0,e1=Y[0]-(y0-.05),Y[-1]-(y2-.05);print('   shoda',best[0],'konce nad břehem',round(e0,2),round(e1,2))
        m=min(4,N//3);Y[:m]-=e0*(1-np.arange(m)/m)**1.5;Y[-m:]-=e1*(1-np.arange(m)[::-1]/m)**1.5
        out['l'].append([rl(LineString([at(0),at(n)])),3 if q==24 else 2.4 if n>25 else 2.2,[round(float(v),2) for v in Y]]);continue
    ss=np.arange(-Z,n+Z+.01,2);P=np.array([at(s) for s in ss]);T=np.array([at(s+.5)-at(s-.5) for s in ss]);T/=np.hypot(*T.T)[:,None];N=np.c_[-T[:,1],T[:,0]]
    y=np.median(sv(P[:,None]+N[:,None]*np.array([-1,-.5,0,.5,1.])[None,:,None]),1);g=gv(P);on=(ss>=0)&(ss<=n);bd=y<g-1;y[bd]=np.interp(ss[bd],ss[~bd],y[~bd]);raw=y.copy();dk=np.where(on)[0]
    if n>=13:v=raw[dk];md=nd.median_filter(v,min(15,len(v)|1),mode='nearest');k=abs(v-md)<.6;y[dk]=nd.median_filter(np.interp(ss[dk],ss[dk][k],v[k]),3,mode='nearest')
    else:ya=np.median(g[(ss>=-5)&(ss<=-1)]);yb=np.median(g[(ss>=n+1)&(ss<=n+5)]);y[dk]=ya+(yb-ya)*ss[dk]/n+.08
    ap=~on;y[ap]=np.where((raw[ap]-g[ap]<1.8)&(raw[ap]>g[ap])&(n>=20),raw[ap],g[ap]);y[ap]=nd.median_filter(y,5,mode='nearest')[ap]
    for a1,b1,d in((dk[0],-1,-1),(dk[-1],len(y),1)):
        for k in range(a1+d,b1,d):y[k]=np.clip(y[k],y[k-d]-.16,y[k-d]+.16)
    y=nd.gaussian_filter1d(y,.8,mode='nearest');W=[];off=[]
    for k in np.flatnonzero(on):
        c=np.arange(-14,14.01,.5);v=sv(P[k]+N[k]*c[:,None]);i=j=28
        while i>0 and abs(v[i-1]-y[k])<.9:i-=1
        while j<56 and abs(v[j+1]-y[k])<.9:j+=1
        if v[max(0,i-5):i+1].min()<y[k]-.9 and v[j:j+6].min()<y[k]-.9:W.append((j-i)/2);off.append((c[i]+c[j])/2)
    wt=float(np.median(W)) if W else None;w=r['w'];sw=.5
    if wt:
        if wt>=w+2.4:sw=min(2.2,(wt-w)/2-.1) if wt-w<4.6 else 1.6;w=max(w,wt-2*sw)
        else:w=max(2.6,min(w,wt-.9));sw=max(.45,(wt-w)/2)
    if q==6:w,sw=7,1.5
    if q==15:w,sw=8,1.6
    print(q,r['nm'],r['cl'],'L',round(n),'w',round(w,1),'+',round(sw,2),'laser',wt,'posun osy',off and round(float(np.median(off)),1),'výška',[round(float(v),1) for v in y[::3]],'nad dnem',round(float((y-g)[on].max()),1))
    out['b'].append([r['nm'],r['cl'],round(w,1),round(sw,2),rl(ax),[round(float(v),2) for v in y]])
json.dump(out,open(M+'mosty_zap.json','w'),ensure_ascii=False)
