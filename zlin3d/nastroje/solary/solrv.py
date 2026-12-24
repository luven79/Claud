# výběr ploch panelů na potvrzených budovách -> sola/rsel.json; kontrolní listy s obrysy: python3 solrv.py [od do soubor]
import json,sys,math,numpy as np
from shapely.geometry import Polygon
S='/tmp/claude-0/s/296628641854/scratchpad/'
A=[e for w in range(3) for e in json.load(open(S+f'sola/r{w}.json'))];p=np.load(S+'sola/rp.npy');L={int(k):v for k,v in json.load(open(S+'sola/rlab.json')).items()}
def rc(e):
    a=math.radians(e[5]);c,s=math.cos(a),math.sin(a);return Polygon([(e[1]+u*c-v*s,e[2]+u*s+v*c) for u,v in((-e[3]/2,-e[4]/2),(e[3]/2,-e[4]/2),(e[3]/2,e[4]/2),(-e[3]/2,e[4]/2))])
by={};sel={}
for k,e in enumerate(A):
    if L.get(e[0]) and e[13]<.3:by.setdefault(e[0],[]).append(k)
for i,ks in by.items():
    mx=max(p[k] for k in ks);G=[]
    # hlavní řady: stejný jas a barva jako nejjistější kus
    b=A[max(ks,key=lambda k:p[k])];
    for k in sorted(ks,key=lambda k:-p[k]*(1+.15*math.log(1+A[k][3]*A[k][4]))):
        e=A[k];lim=.2 if L[i]==1 else .26
        sim=abs(e[7]-b[7])<16 and abs(e[8]-b[8])<9 and min(e[3],e[4])>.85 and e[12]>25 and L[i]==1
        if p[k]<(lim*.62 if sim else lim):continue
        r=rc(e)
        if any(r.intersection(q).area>.25*min(r.area,q.area) for q in G):continue
        G.append(r);sel.setdefault(i,[]).append(e[:10])
json.dump([e for v in sel.values() for e in v],open(S+'sola/rsel.json','w'));print('budov',len(by),'s výběrem',len(sel),'ploch',sum(map(len,sel.values())),'m2',round(sum(e[3]*e[4] for v in sel.values() for e in v)))
if len(sys.argv)>1:
    src=open(S+'solra.py').read();exec(src[src.index('from PIL'):src.index("S='/tmp")]);import os
    a0,a1=int(sys.argv[1]),int(sys.argv[2]);O=sorted(by);T=O[a0:a1];nc=12;W=158;im=Image.new('RGB',(W*nc,(W+12)*math.ceil(len(T)/nc)));C={}
    exec(src[src.index('def til'):src.index('for n,i in')])
    d=None
    for n,i in enumerate(T):
        B=[A[k] for k in by[i] if p[k]>.12] or [A[k] for k in by[i]];V=sel.get(i,[]);Q=V or B;cx=(min(e[1] for e in Q)+max(e[1] for e in Q))/2;cz=(min(e[2] for e in Q)+max(e[2] for e in Q))/2
        hw=min(26,max(8,max(max(e[1] for e in Q)-min(e[1] for e in Q),max(e[2] for e in Q)-min(e[2] for e in Q))/2+5));t=Image.new('RGB',(int(hw*16),int(hw*16)))
        for a in range(math.floor((cx-hw)/250),math.floor((cx+hw)/250)+1):
            for c in range(math.floor((cz-hw)/250),math.floor((cz+hw)/250)+1):t.paste(til(a,c),(round((a*250-cx+hw)*8),round((c*250-cz+hw)*8)))
        q=(n%nc*W,n//nc*(W+12));im.paste(t.resize((156,156),Image.LANCZOS),q);d=ImageDraw.Draw(im);f=156/(2*hw)
        for e in V:
            P=[(q[0]+(x-cx+hw)*f,q[1]+(z-cz+hw)*f) for x,z in rc(e).exterior.coords];d.line(P,fill=(255,235,0),width=1)
        d.text((q[0]+2,q[1]+156),f'{a0+n}',fill=(255,255,255))
    im.save(S+sys.argv[3])
