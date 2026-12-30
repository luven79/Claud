import json,math
exec(open('cerp/vyu.py').read().split("if __name__")[0])
S=STRtree([o[1] for o in O])
L=[]
for k,(q,p,v,a) in enumerate(O):
    st=q[2]
    if q[7]!=-1:pass
    nb=[O[i][0][2] for i in S.query(p.buffer(1.2)) if i!=k and O[i][1].distance(p)<1.2 and O[i][1].area>120]
    blz=sum(1 for i in S.query(p.buffer(30)) if O[i][0][2]=='bata' and O[i][1].area>150)
    t=q[5];c=p.centroid
    if st=='house' and p.area>28:
        if v in(1,12,13,16,17,10,4,18) :L.append(('hala',k,v,t,round(p.area),q[8],round(c.x,1),round(c.y,1),nb,blz))
        elif v in(5,14,15,9,20,11) and t==1:L.append(('ver',k,v,t,round(p.area),q[8],round(c.x,1),round(c.y,1),nb,blz))
        elif t==1 and (v in(None,19)) and ('bata' in nb or blz>=2):L.append(('svit',k,v,t,round(p.area),q[8],round(c.x,1),round(c.y,1),nb,blz))
        elif t==1 and v in(None,19) and p.area>60 and nb and not set(nb)&{'house','brick','panelak'}:L.append(('prist',k,v,t,round(p.area),q[8],round(c.x,1),round(c.y,1),nb,blz))
    if st=='plain' and v in(3,6,7) and p.area>70 and q[8]>4.5 and not nb:L.append(('dum',k,v,t,round(p.area),q[8],round(c.x,1),round(c.y,1),nb,blz))
print(Counter(l[0] for l in L))
json.dump([[l[0],O[l[1]][0][0],*l[2:]] for l in L],open('cerp/vyu.json','w'))
for l in sorted(L,key=lambda l:(l[0],-l[4])):print(*l)
