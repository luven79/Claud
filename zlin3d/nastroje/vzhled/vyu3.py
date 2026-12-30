import json,math
exec(open('cerp/vyu2.py').read().split("print(Counter(l[0]")[0])
V=json.load(open('cerp/vyud.json'))
V=[q for q in V if not(math.hypot(q[0]/10-1640,q[1]/10+2426)<8) and not(q[0]<-28500 and q[1]<-49000)]
key=lambda q:(round(sum(q[1][::2])/(len(q[1])//2)*10),round(sum(q[1][1::2])/(len(q[1])//2)*10))
M={(q[0],q[1]):q[2] for q in V};ST=[M.get(key(o[0]),o[0][2]) for o in O];Vk=set(M);n0=len(V)
for kolo in range(3):
    m=0
    for k,(q,p,v,a) in enumerate(O):
        if ST[k]!='house' or p.area<9 or v in(7,6,8,3,20) or q[5] not in(1,-1):continue
        if q[0]<14734 and v is None and q[7]==-1:pass
        c=p.centroid
        if c.x<-2850 and c.y<-4900:continue
        nb=[]
        for i in S.query(p.buffer(1)):
            if i==k:continue
            w=p.buffer(.6).intersection(O[i][1].boundary).length
            if w>1.5:nb.append((w,ST[i],O[i][1].area,i))
        if not nb or any(s in('house','brick','panelak') and A>25 for w,s,A,i in nb):continue
        w,s,A,i=max(nb)
        if s not in('bata','plain','panel','obec','hbrick'):continue
        if s=='bata' and (p.area<45 or q[8]<3.3):s='plain'
        ST[k]=s;V.append([*key(q),s,1 if v==18 else 0]);m+=1
        print(kolo,s,round(c.x),round(c.y),round(p.area),q[8],v)
    if not m:break
print(n0,len(V),len({(q[0],q[1]) for q in V}))
json.dump(V,open('cerp/vyud.json','w'))
