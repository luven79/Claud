"""autr84.py – vyřadí auta v trávě, která na zvětšeném snímku nejsou auta (skleníky, kůlny, solární panely, přístřešky); jednorázově"""
import json
p='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(p));L=json.load(open('autz84.json'))
V=[1,11,14,19,30,33,38,45,50,51,52,54,56,58,60,64,66,73,75,79,81,82,98,100,101,102,103,112,119,122,124,132,133,135,146,148,152,153,159,168,178,179,180,183,186,195,202,205,209,214,215,217,220,224,225,226,236,246,257,259,40]+[9,85,114,125,136,150,158,167,200,208,211,239,252]
a=J['a'];n=len(a)//4;R=set()
for q in V:
    k,x,z,an,_=L[q];assert abs(a[4*k]/10-x)<.06 and abs(a[4*k+1]/10-z)<.06;R.add(k)
json.dump([[L[q][1],L[q][2]] for q in V],open('autr84.json','w'))
J['a']=[v for k in range(n) if k not in R for v in a[4*k:4*k+4]];json.dump(J,open(p,'w'),separators=(',',':'));print(n,'->',len(J['a'])//4)
