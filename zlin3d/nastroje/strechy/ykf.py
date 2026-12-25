"""Ručně dělané budovy: svislý koeficient YK, aby střecha seděla na laser. Vypíše i ty, kterým jedna výška nestačí."""
import json,pickle,sys,re,numpy as np
from cleny import dsm,gr,cena,S
M=pickle.load(open(S+sys.argv[1],'rb'));D={q[0]:q for q in json.loads(json.loads(open(S+sys.argv[2]).read()[5:]))};I=set(json.load(open(S+'castii.json')));NE=set(json.load(open(S+'casti_ne.json')))
OK={'house','plain','brick','shed','panelak','panel','bata','obec','hbrick','kgrey','kbrick'}
YK=dict((int(a),float(b)) for a,b in re.findall(r'(\d+):([\d.]+)',re.search(r'const YK=\{([^}]*)\}',open(S+sys.argv[3]).read()).group(1)));O={};Z=[]
for i,(st,a) in M.items():
    if i in I or i not in D or st in OK and i not in NE and len(a)<100 or D[i][6]>.5 or st in('letna','chlad','komin','church','krcek','pruchod',''):continue
    s=set(map(tuple,a[:,:2]));c=np.array([all((x+p,z+q) in s for p in(-1,0,1) for q in(-1,0,1)) for x,z in a[:,:2]])
    if c.sum()<12:continue
    b=a[c];x,z=b[:,0]+.5,b[:,1]+.5;y=b[:,2]/10;v=np.asarray(dsm(x,z),float);k=np.isfinite(v)
    if k.mean()<.8:continue
    x,z,y,v=x[k],z[k],y[k],v[k];p=D[i][1][0];ga=float(np.mean(gr(p[::2],p[1::2])))
    if (v-gr(x,z)>1.6).mean()<.75:continue
    c0=cena(y-v);w=float((abs(y-v)>1).mean())
    if c0<.6 or w<.33:continue
    F=np.arange(.6,1.5,.01);C=[cena(ga+(y-ga)*f-v) for f in F];j=int(np.argmin(C));f=float(F[j]);r=[i,st,len(a),round(c0,2),round(C[j],2),round(f*YK.get(i,1),2),round(float(np.median(y-v)),2),int(x.mean()),int(z.mean())]
    if C[j]<.62*c0 and .7<=f<=1.4 and C[j]<1.3:O[i]=round(f*YK.get(i,1),2);r.append('OK')
    if 'OK' not in r or C[j]>.6:Z.append(r)
json.dump({**YK,**O},open(S+'yk.json','w'));print(len(O),O)
print('zbývá',len(Z));[print(r) for r in sorted(Z,key=lambda r:-r[2]*r[4])[:70]]
