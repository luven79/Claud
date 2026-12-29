import json,numpy as np
A=np.array(json.loads(json.loads(open('/tmp/claude-0/s/296628641854/scratchpad/hl.txt').read().strip()[5:])));L=np.load('/tmp/claude-0/s/296628641854/scratchpad/reka84/hl.npy')
t=np.arange(-14,15);lo=L[:,5];hi=L[:,6];
sp=[];ym=[]
for r,a,b in zip(A,lo,hi):
    m=(t>=a)&(t<=b);v=r[m]
    sp.append(np.ptp(v) if m.any() else np.nan);ym.append(np.median(v) if m.any() else np.nan)
sp=np.array(sp);ym=np.array(ym)
print('příčné převýšení hladiny',np.nanpercentile(sp,[10,50,75,90,99,100]).round(2))
wl=L[:,4];d=ym-2.05-wl;print('hladina model − laser',np.nanpercentile(d,[0,10,50,90,100]).round(2))
print('po proudu stoupá',np.nansum(np.diff(ym)>.3),np.round(np.diff(ym)[np.abs(np.diff(ym))>.8],1)[:20])
for i in np.argsort(-np.nan_to_num(sp))[:10]:print(L[i,:2],sp[i].round(2),A[i][6:23:2])
