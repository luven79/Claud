"""Zaparkovaná auta, která se v datech překrývají (stejné místo na dvou snímcích): nechá se jen jedno z nich."""
import json,math,sys
Z='/home/user/Claud/zlin3d/zlin_auta.json';a=json.load(open(Z));A=a['a'];C=[A[i:i+4] for i in range(0,len(A),4)];G={}
def corners(c,l=4.2,w=1.6):
    t=math.radians(c[2]);u=(math.cos(t),math.sin(t));x,z=c[0]/10,c[1]/10;return [(x+u[0]*l/2*p-u[1]*w/2*q,z+u[1]*l/2*p+u[0]*w/2*q) for p,q in((1,1),(1,-1),(-1,-1),(-1,1))]
def over(a,b):
    P,Q=corners(a),corners(b)
    for t in(a[2],a[2]+90,b[2],b[2]+90):
        u=(math.cos(math.radians(t)),math.sin(math.radians(t)));p=[x*u[0]+z*u[1] for x,z in P];q=[x*u[0]+z*u[1] for x,z in Q]
        if min(max(p),max(q))-max(min(p),min(q))<.35:return False
    return True
for ax in(0,90):  # osa auta: která varianta dává méně překryvů
    pass
keep=[];n=0
for c in C:
    k=(c[0]//50,c[1]//50);hit=any(over(c,d) for i in(-1,0,1) for j in(-1,0,1) for d in G.get((k[0]+i,k[1]+j),()))
    if hit:n+=1;continue
    G.setdefault(k,[]).append(c);keep.append(c)
print('aut',len(C),'překrytých',n)
if len(sys.argv)>1:a['a']=[v for c in keep for v in c];json.dump(a,open(Z,'w'),separators=(',',':'));print('zapsáno')
