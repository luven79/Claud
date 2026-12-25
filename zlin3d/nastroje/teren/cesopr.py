"""Cesty, které v mapě vedou pod zemí nebo přes svislou zeď: [začátek, konec, nová osa | null, šířka]. Stejná tabulka pro model (pr80) i pro výpočet terénu (rds2.txt)."""
CO=[
[[236.9,-1637.2],[224.6,-1637.4],None],[[287.8,-1656.5],[271.8,-1656.5],None],          # podzemní garáže pod stáním na Podlesí
[[527.9,-1312.6],[614.9,-1288.7],None],[[614.5,-1274.1],[590.6,-1288.4],None],            # garáže pod trávníkem, předpolí je samostatná plocha
[[473.5,-1322.2],[473.8,-1295.5],None],[[474.1,-1273.5],[473.8,-1295.5],[474.1,-1273.5,474,-1280.1,473.9,-1291.6]],
[[597.9,-1377.5],[571.8,-1395.2],'x>577.2'],
[[-147,303.9],[-147.3,359.4],[-147,303.9,-146.2,314,-145.6,322],6.6],
[[-232.3,374.4],[-183.7,382.8],[-232.3,374.4,-227.4,374.9,-223,376,-219.4,376.7],3.8],
[[-224.5,369.3],[-186.1,405.2],None],                                                     # dlážděný pás náměstí se kreslí zvlášť
[[467.5,-332.2],[485.6,-325.4],'x>469.8'],[[869.9,-884.3],[869.6,-904],None],[[1464.7,-1667.4],[1462.9,-1696.4],'z>-1693.9'],[[-764.3,525],[-749.9,562.3],'z>531.6'],
]
import math
def orez(l,c):
    ax=0 if c[0]=='x' else 1;s=1 if c[1]=='>' else -1;v=float(c[2:]);f=lambda p:s*(p[ax]-v);P=[l[i:i+2] for i in range(0,len(l),2)];O=[]
    for k,p in enumerate(P):
        if k and (f(P[k-1])>=0)!=(f(p)>=0):
            q=P[k-1];t=f(q)/(f(q)-f(p));O.append([round(q[0]+(p[0]-q[0])*t,1),round(q[1]+(p[1]-q[1])*t,1)])
        if f(p)>=0:O.append(p)
    return [v for p in O for v in p]
if __name__=='__main__':
    import json,shutil,os
    if not os.path.exists('rds2_puv.txt'):shutil.copy('rds2.txt','rds2_puv.txt')
    R,ZB,PP=json.loads(json.loads(open('rds2_puv.txt').read()[5:]));T=[];O=[];n=0
    for r in R:
        l=r[2];e=None
        for c in CO:
            if math.hypot(l[0]-c[0][0],l[1]-c[0][1])<.15 and math.hypot(l[-2]-c[1][0],l[-1]-c[1][1])<.15:e=c
        if e is None:O.append(r);continue
        n+=1
        if e[2] is None:continue
        r=[r[0],e[3] if len(e)>3 else r[1],orez(l,e[2]) if isinstance(e[2],str) else e[2]];O.append(r)
    J=[]
    D=[*json.load(open('/home/user/Claud/zlin3d/zlin.json'))['r'],*json.load(open('/home/user/Claud/zlin3d/zlin_ulice.json'))]
    for c in CO:
        L=[r[3] for r in D if math.hypot(r[3][0]-c[0][0],r[3][1]-c[0][1])<.15 and math.hypot(r[3][-2]-c[1][0],r[3][-1]-c[1][1])<.15]
        if not L:print('nenalezeno',c);continue
        nl=None if c[2] is None else orez(L[0],c[2]) if isinstance(c[2],str) else c[2];J.append([*c[0],*c[1],nl,*c[3:]])
    open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([O,ZB,PP],separators=(',',':'))));json.dump(J,open('cesopr.json','w'),separators=(',',':'));print('upraveno',n,'v tabulce',len(J));[print(j) for j in J if j[4]]
