import json,numpy as np
W,G=json.loads(json.loads(open('zdp.txt').read()[5:]));bad=[]
for k,f,x,z,R in W:
    R=np.array(R)
    if len(R)<6:continue
    a=R[:,1:3].mean(1);b=R[:,3:5].mean(1);top,bot=(a,b) if np.median(a)>np.median(b) else (b,a);h=np.median(top-bot)
    def rough(v):
        n=len(v);return max([abs(v[i]-(v[i-w//2]+v[i+w//2])/2) for w in(6,10,16) for i in range(w//2,n-w//2)]+[0])
    bad.append((round(rough(top),2),round(rough(bot),2),k,round(x),round(z),len(R),round(h,1)))
t=np.array([b[0] for b in bad]);u=np.array([b[1] for b in bad]);print(len(bad),'zdí; vršek p50/90',np.percentile(t,[50,90]),'>0.4:',(t>.4).sum(),'spodek p50',np.median(u),'>0.5',(u>.5).sum());bad.sort(reverse=True);print([tuple(float(v) for v in b) for b in bad[:14]])
