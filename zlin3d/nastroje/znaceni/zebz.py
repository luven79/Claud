"""zebz.py [zapis] – složí doladěné přechody, vyřadí dvojité a zapíše do zlin_znaceni.json (r = pruhy, z = přechody pro značky)"""
import json,sys,numpy as np
import zebr as Z
F='/home/user/Claud/zlin3d/zlin_znaceni.json';q=json.load(open(F));r=np.radians
O=sum([json.load(open(f'zeb/r{k}.json')) for k in range(4)],[])
K=[]
for nm,s,B in O:
    if nm in('M0','M24','M66','M74','M9','E187','E207','E243'):continue
    if B is None or B['n']<3:print('vynechán',nm,s[:2]);continue
    if nm=='M64':B.update(p=[[-516.9+.93*k,-289.1+.84*k] for k in range(6)],sg=[[-1.3,1.3]],a=r(10),L=2.6)
    if nm=='E156':B['p']=[p for p in B['p'] if p[1]>min(t[1] for t in B['p'])+2.7]
    if nm=='E156':B['p']=B['p'][:4]+B['p'][8:]
    K.append((nm,B))
for nm,a in(('M0',(-752.9,-191.9,r(80),6.5,3.4,-.6,12)),('M74',(745.6,-377.8,r(17),6.5,2.4,-.1,8)),('J1',(3633.4,419,r(-3),4,3.1,0,5)),('J2',(3633.3,425.8,r(-3),4,3.1,0,5)),('J3',(3671,404.7,r(-42),4,2.8,0,8)),('J4',(3675.9,409.9,r(-68),5,2.9,0,8)),('M9',(65.4,-991.8,r(85),3.4,3.6,0,10))):
    B=Z.lad(*a[:5],sk=a[5],da=a[6],ext=.9)
    if B:K.append((nm,B))
    else:print('nenalezen',nm)
V=[t for t in json.load(open('zeb/vm.json')) if t[0][0]=='E' and t[0][1]==243][0];B=Z.lad(*V[1][1][:5],da=4,ext=2);K.append(('E243b',B))
K.append(('M24',dict(p=[[-979.3,-148.45],[-979.6,-147.35],[-979.9,-146.2]],sg=[[-1.45,1.45]],a=r(-4),L=2.9,lam=1.1,sc=9,n=3)))
K.append(('M66',dict(p=[[1828-.05*k,87.7+k] for k in range(7)],sg=[[-1.55,1.55]],a=0.,L=3.1,lam=1.,sc=9,n=7)))
Q=np.array(q['z'],float).reshape(-1,5)/[20,20,1000,20,20]
for i in(187,207):
    pass
# dvojité: pruh do 0,6 m od už přijatého rovnoběžného pruhu se nekreslí
K.sort(key=lambda t:-t[1]['n']);acc=[];OUT=[]
for nm,B in K:
    c,s=np.cos(B['a']),np.sin(B['a']);P=[]
    for px,pz in B['p']:
        ok=True
        for A,(ac,asn),AP in acc:
            if abs(np.sin(A['a']-B['a']))>.25:continue
            d=np.array(AP)-[px,pz];u=d[:,0]*ac+d[:,1]*asn;v=-d[:,0]*asn+d[:,1]*ac
            if ((np.abs(u)<(A['L']+B['L'])/2-.4)&(np.abs(v)<.62)).any():ok=False;break
        if ok:P.append([px,pz])
    if len(P)<2:continue
    if len(P)<len(B['p']):print('zkrácen',nm,len(B['p']),'->',len(P))
    acc.append((B,(c,s),P));OUT.append((nm,B,P))
print('přechodů',len(OUT),'pruhů',sum(len(p) for _,_,p in OUT))
def uv(B,P,x,z):
    c,s=np.cos(B['a']),np.sin(B['a']);d=np.array(P)-[x,z];return d[:,0]*c+d[:,1]*s,-d[:,0]*s+d[:,1]*c
def v_oblasti(x,z,a,l=0):
    for nm,B,P in OUT:
        if abs(np.sin(a-B['a']))>.3 or np.hypot(P[0][0]-x,P[0][1]-z)>30:continue
        u,v=uv(B,P,x,z)
        if ((np.abs(u)<B['L']/2+.9)&(np.abs(v)<1.1)).any():return True
    return False
R=np.array(q['r'],float).reshape(-1,5);keep=[];zb=0;sm=[]
for t in R:
    x,z,L,w,a=t[0]/20,t[1]/20,t[2]/20,t[3]/200,t[4]/1000
    if t[3]==50 and L<5.05+.1:
        inold=False
        for e in Q[np.hypot(Q[:,0]-x,Q[:,1]-z)<14]:
            d0,d1=e[0]-x,e[1]-z;c,s=np.cos(e[2]),np.sin(e[2])
            if abs(d0*c+d1*s)<e[4]/2+.6 and abs(-d0*s+d1*c)<e[3]/2+.7:inold=True;break
        if inold or v_oblasti(x,z,a):zb+=1;continue
    if t[3]==50 and L<5.05:
        c,s=np.cos(a),np.sin(a);u=np.linspace(-L/2+.2,L/2-.2,9);g=lambda o:np.log(np.nan_to_num(Z.M.smp(x+u*c-o*s,z+u*s+o*c)).mean(-1)+10).mean()
        k=max(g(o)-max(g(o-.65),g(o+.65)) for o in(-.3,-.15,0,.15,.3))
        if k<.045:sm.append((round(x),round(z)));continue
    keep.append([int(v) for v in t])
print('neviditelné čárky pryč',len(sm),sm);print('r: starých pruhů pryč',zb,'zbylo w50',sum(t[3]==50 for t in keep),'z',len(R))
nl=[];nz=0
for l in q['l']:
    d=np.array(l[3:],float).reshape(-1,2);Ln=np.hypot(d[:,0],d[:,1]).sum()/20;e=d.sum(0);xm,zm=l[1]/20+e[0]/40,l[2]/20+e[1]/40
    if Ln<5 and l[0]>=20 and v_oblasti(xm,zm,np.arctan2(e[1],e[0])):nz+=1;continue
    nl.append(l)
print('l: krátkých čar v přechodech pryč',nz)
new=[];zz=[]
for nm,B,P in OUT:
    c,s=np.cos(B['a']),np.sin(B['a'])
    for px,pz in P:
        for u,w in B['sg']:new.append([round((px+(u+w)/2*c)*20),round((pz+(u+w)/2*s)*20),round((w-u)*20),50,round(B['a']*1000)])
    P=np.array(P);v=-P[:,0]*s+P[:,1]*c;m=P.mean(0);zz+= [round(m[0]*20),round(m[1]*20),round(float(np.arctan2(s,c)%np.pi)*1000),round((v.max()-v.min()+.6)*20),round(B['L']*20)]
json.dump([[nm,B['sg'],B['a'],P if isinstance(P,list) else P.tolist()] for nm,B,P in OUT],open('zeb/konec.json','w'))
if 'zapis' in sys.argv:
    q['r']=[v for t in keep+new for v in t];q['z']=zz;q['l']=nl;json.dump(q,open(F,'w'),separators=(',',':'));print('zapsáno')
