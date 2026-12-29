"""hrzap.py [zapis] – vybere z hrcar.json potvrzené čáry hřišť a zapíše klíč h do zlin_znaceni.json: číslo -> [branky, čáry*10, kruhy (s,t,r *10, úhly *100)]"""
import json,sys,numpy as np
A=json.load(open('hrcar.json'));Q={q[0]:q for q in json.load(open('hri79.json'))}
W={23:(5,21,10),66:(4,99,6.4),69:(5,99,10),70:(4,99,5.6),101:(5,99,99),163:(3.5,8,5),206:(5,12.4,6.2),242:(5,14,8),299:(6,14,8),333:(4,99,99),383:(4,99,99),386:(6,99,99),396:(5,99,99),531:(6,13,5),612:(6,99,99),643:(6,12.6,6.5),878:(6,99,99),897:(4,99,99),938:(5,10,6),959:(6,12.4,6.2),967:(5,11,6.5),978:(4.5,10,6),1807:(5,99,99),1808:(6,10,6),1916:(5,99,99),1950:(6,12.6,6.2),1965:(5,10,6.2),1973:(5,12.4,6.2),1977:(5,12.4,6.2),1947:(4,99,99),2261:(4,99,99),2322:(6,13,7)}
BR=set('13 69 70 142 153 160 169 206 257 396 508 531 609 611 640 643 645 691 795 869 878 938 959 961 967 968 978 1808 1909 1947 1950 1965 1973 1977 2408 897 333 256 361 709 1910 1949 1926 2347 2348'.split())
VEN=[660,2321,899,876,2218,2219,2267,2270]
O={str(g):None for g in VEN};O.update({str(g):[0,[],[]] for g in(256,361,709,2298,1910,1949,1926)});n=m=0
for g,(R,K) in A.items():
    if int(g) in(1921,1922,1976):continue
    q=Q[int(g)];o=[];k=[]
    if int(g) in W:
        ml,a,b=W[int(g)]
        for l in R:
            L=np.hypot(l[2]-l[0],l[3]-l[1]);cs,ct=(l[0]+l[2])/2,(l[1]+l[3])/2
            if L<ml or abs(cs)>a or abs(ct)>b or max(abs(l[1]),abs(l[3]))>min(b,q[6]/2)+.8 or max(abs(l[0]),abs(l[2]))>min(a,q[5]/2)+.8:continue
            o+=[round(v*10) for v in l];n+=1
        if int(g)!=70:k=[[round(e*(10 if i<3 else 100)) for i,e in enumerate(c)] for c in K];m+=len(k)
        if int(g)==66:k=[c for c in k if c[3]]
    O[g]=[0 if g in BR else 1,o,k]
for g,pl in((591,1),(637,1),(677,1),(744,0),(745,0),(2361,0)):O[str(g)]=[0,[],[],pl]   # „tenis“ v mapě, na snímku bez čar i sítě
O['2322']=[0,[],[]]   # čáry i ovál viz MAL v index.html
print(len(O),'hřišť, čar',n,'kruhů',m)
if 'zapis' in sys.argv:
    F='/home/user/Claud/zlin3d/zlin_znaceni.json';z=json.load(open(F));z['h']=O;json.dump(z,open(F,'w'),separators=(',',':'))
