"""Domy, jejichž celá střecha je po přepočtu terénu posunutá proti laseru o víc než 0,3 m: oprava výšky do doplnky.v (přičte se)."""
import json,math,pickle,sys,numpy as np
from jehl import _r
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm']
D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))};B=pickle.load(open('strv4_66.pkl','rb'))
Z='/home/user/Claud/zlin3d/';S=json.load(open(Z+'zlin_strechy.json'));C=json.load(open(Z+'zlin_casti.json'));P=json.load(open(Z+'zlin_doplnky.json'));r5=lambda v:math.floor(v*100+.5)
cst={tuple(r[:3]) for r in C}|{tuple(r[:3]) for r in P['k']}|{tuple(r[:3]) for r in S if type(r[3]) is not int};V={tuple(e[:3]):e[3] for e in P['v']};n=0;m2=0;L=[]
for i in B:
    st=B[i][0]
    if i not in D or i in _r or D[i][6] or st not in('house','plain','shed','panelak','brick','panel','bata','obec',''):continue
    a=np.array(B[i][1],float).reshape(-1,3);v=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);k=np.isfinite(v)
    if k.sum()<12:continue
    e=a[k,2]/10-v[k];sh=float(np.median(e))
    if abs(sh)<.3 or abs(sh)>5:continue
    if np.mean(np.minimum(abs(e-sh),4))>np.mean(np.minimum(abs(e),4))-.2 or np.mean(abs(e-sh)<.6)<.6:continue
    o=D[i][1][0];q=(r5(o[0]),r5(o[1]),(r5(o[2])+r5(o[3]))*100+len(o))
    if q in cst:continue
    V[q]=V.get(q,0)+round(-sh*100);n+=1;m2+=k.sum();L.append((i,st,int(k.sum()),round(sh,2)))
print('opraveno',n,'domů',m2,'m2',L[:12],[l for l in L if l[0] in(3608,15725,26105,15723)])
if len(sys.argv)>1:P['v']=[[*k,v] for k,v in V.items() if abs(v)>=10];json.dump(P,open(Z+'zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False);print('zapsáno')
