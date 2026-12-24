# pravidla: šířka vozovky a na které straně chodník není -> zlin_sirky.json {w:{klíč:šířka}, c:{klíč:"0..3" po 10 m}} (bit 1 = vlevo není, bit 2 = vpravo není)
import json,math,sys,numpy as np
Z='/home/user/Claud/zlin3d/';S='/tmp/claude-0/s/296628641854/scratchpad/';V=json.load(open(S+'sirv.json'))
src=open(S+'r51_vydano.html').read();import re
RUC={'d'+v for v in re.findall(r'D\.r\[(\d+)\]',src)}|{'d'+v for v in re.findall(r'ri===(\d+)',src)}
R={}
for k,f in(('d','zlin.json'),('u','zlin_ulice.json'),('w','zlin_zapad.json')):
    J=json.load(open(Z+f));J=J if isinstance(J,list) else J['r']
    for i,r in enumerate(J):R[k+str(i)]=r
W={};C={};st=dict(uz=0,vlevo=0,bez=0,okna=0)
def med(v,i,j,h=2):
    q=[v[a][j] for a in range(max(0,i-h),min(len(v),i+h+1)) if v[a][j]];return (float(np.median(q)),len(q)) if q else (None,0)
for k,v in V.items():
    r=R[k];w=r[1]
    if k in RUC or r[2]=='Hlavničkovo nábř.' or k=='d4103':continue
    both=[e[1]+e[2] for e in v if e[1] and e[2]];ass=[abs(e[1]-e[2]) for e in v if e[1] and e[2]]
    nw=w;one=[2*(e[1] or e[2]) for e in v if (e[1] or e[2]) and not(e[1] and e[2])]
    if len(both)<max(3,.3*len(v)) and len(both)+len(one)>=max(3,.35*len(v)):both=both+one;ass=ass or [0]
    if len(both)>=max(2,.2*len(v)):
        T=float(np.percentile(both,60))
        if T<w-.4 and np.median(ass)<1.8:nw=max(2.8 if r[0]=='service' else 3,round(T*2)/2);W[k]=nw;st['uz']+=1
    if r[0]=='service':continue
    ev=[[0]*len(v),[0]*len(v)]   # +1 chodník doložen, −1 není, 0 nevidět
    for i,e in enumerate(v):
        for j in(0,1):
            m=e[1+j];un=e[3+j]
            if m is None:ev[j][i]=1 if un<.35 else 0
            else:
                g=m-nw/2;ev[j][i]=-1 if g<1.35 else (1 if g<3.6 else .4)
    cen=any(-900<r[3][a]<750 and -520<r[3][a+1]<620 for a in range(0,len(r[3]),2)) if k[0]=='d' else False
    tot=[sum(q) for q in ev];kn=[sum(1 for a in q if a) for q in ev];s=''
    for i in range(len(v)):
        b=0;st['okna']+=1
        for j,bit in((0,1),(1,2)):
            q=ev[j][max(0,i-3):i+4];a=sum(q)+(.35*tot[j]/max(1,kn[j]))*2
            if a<-.2 or (abs(a)<=.2 and not cen):b|=bit
        s+=str(b);st['bez']+=b>0;st['vlevo']+=b==3
    if s.strip('0'):C[k]=s
print(st,len(W),len(C))
json.dump({'w':W,'c':C},open(Z+'zlin_sirky.json','w'),separators=(',',':'))
if len(sys.argv)>1:
    import random;random.seed(int(sys.argv[1]));L=[]
    for k in random.sample([q for q in sorted(R) if q in V],2500):
        r=R[k];s=C.get(k,'0'*len(V[k]))
        if len(s)<8 or r[0] in('tertiary','service') or s[len(s)//2]=='3':continue
        i=len(s)//2
        p=r[3];t=v0=V[k][i][0];
        for a in range(0,len(p)-3,2):
            Lg=math.hypot(p[a+2]-p[a],p[a+3]-p[a+1])
            if t<=Lg:break
            t-=Lg
        x=p[a]+(p[a+2]-p[a])*t/Lg;z=p[a+1]+(p[a+3]-p[a+1])*t/Lg;L+=[(round(x),round(z))];print(k,r[1],W.get(k),s[max(0,i-2):i+3],V[k][i][1:3],r[2],round(x),round(z))
        if len(L)>=12:break
    open(S+'sirl.txt','w').write(' '.join(f'{x} {z}' for x,z in L))
