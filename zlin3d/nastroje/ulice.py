# ulice.py "jméno" [krok] -> body a směry podél ulice (vypíše JSON pro sv.sh)
import json,sys,math,re
Z='/home/user/Claud/zlin3d/'
R=[(r[2],r[1],r[3],r[0]) for f in('zlin.json','zlin_zapad.json') for r in json.load(open(Z+f))['r']]+[(r[2],r[1],r[3],r[0]) for r in json.load(open(Z+'zlin_ulice.json'))]
def ul(nm):return [(w,l,k) for n,w,l,k in R if n==nm]
if __name__=='__main__':
    if len(sys.argv)<2:
        import collections
        c=collections.Counter()
        for n,w,l,k in R:
            if n and -3500<l[0]<4000 and l[1]<3200:c[n]+=sum(math.dist(l[i:i+2],l[i+2:i+4]) for i in range(0,len(l)-2,2))
        print(len(c),[(n,round(v)) for n,v in c.most_common()])
    for nm in sys.argv[1:]:
        for w,l,k in ul(nm):print(nm,k,w,[round(v) for v in l[:2]],'->',[round(v) for v in l[-2:]],round(sum(math.dist(l[i:i+2],l[i+2:i+4]) for i in range(0,len(l)-2,2))))
