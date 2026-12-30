import json
f=lambda p:{(o[1],o[2],o[3]):o for o in json.loads(json.loads(open(p).read()[5:]))}
a,b=f('slep_85.txt'),f('slep.txt')
ch=[(k,a[k][6],b[k][6],b[k][0],b[k][4],b[k][5],b[k][7]) for k in b if k in a and abs(a[k][6]-b[k][6])>.02]
print(len(a),len(b),'zmen',len(ch),'horsich',[c for c in ch if c[2]<c[1]-.02][:30])
P=[o for o in b.values() if o[1]=='panelak'];print('panelaky pod .2',len([o for o in P if o[6]<.2]))
# strany: slepá plocha strany >85 % a strana > 60 m2 -> počet slepých stran
import collections
def sl(o):return sum(1 for s in o[7].split() if (lambda w,p:w+p>60 and w<.1*(w+p))(*map(int,s.split('/'))))
print('slepych stran pred',collections.Counter(sl(o) for o in a.values() if o[1]=='panelak'),'po',collections.Counter(sl(o) for o in P))
for o in sorted(P,key=lambda o:o[6])[:12]:print(o)
print([o[:6]+[o[7]] for o in P if sl(o)>=3][:40])
