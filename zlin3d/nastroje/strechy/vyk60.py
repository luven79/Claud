import json,math
from jehl import _r
D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))}   # klíče podle původních obrysů
L=[];n=0;r5=lambda v:math.floor(v*100+.5)
S=json.load(open('/home/user/Claud/zlin3d/zlin_strechy.json'));C=json.load(open('/home/user/Claud/zlin3d/zlin_casti.json'));P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))
cst={tuple(r[:3]) for r in C}|{tuple(r[:3]) for r in P['k']}|{tuple(r[:3]) for r in S if type(r[3]) is not int}
for o in json.load(open('vys60.json')):
    i,st,m2,sh,dev,far,hi=o[:7]
    if i not in D or i in _r or abs(sh)<.3 or dev>.5 or hi<.8 or m2<14 or abs(sh)>4 or st not in('house','plain','shed','panelak','brick','panel','bata','obec',''):continue
    a=D[i][1][0];k=(r5(a[0]),r5(a[1]),(r5(a[2])+r5(a[3]))*100+len(a))
    if k in cst or D[i][6]:continue
    L.append([*k,round(-sh*100)])
P['v']=L;json.dump(P,open('/home/user/Claud/zlin3d/zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False);print(len(L))
