import json
O=json.load(open('duch2.json'));keep={5,4,8,13,20,27,35,44,45,46,47,48,51,57,59,60,61,68,76,79,97,98,31,55}
R=[]
for k,o in enumerate(O):
    nm,q,x,z,ar,h,f,ty,ov,at=o
    if k in keep or (-3500<x<-2400 and z<-4600):continue
    new=ov>.5 and (at['kod']>140e6 or (at.get('dokonceni') or 0)>1.6e12)
    if new:print('nová',k,q,x,z,ar);continue
    if ov>.5 and h>=1.0:continue
    R.append([nm,q,x,z,ar,h,f,ty])
json.dump(R,open('duch_r.json','w'));print(len(R),sum(r[4]>=60 for r in R))
