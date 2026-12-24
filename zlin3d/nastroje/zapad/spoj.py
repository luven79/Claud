import json,math,collections
d=json.load(open('sit.json'));r=d['r'];cls={'primary','secondary','tertiary','unclassified','residential','service','unknown','living_street'}
r.append(['residential',6,'U Dřevnice',[-3267,1035.5,-3273.9,1029.3],0])  # MOST
r.append(['residential',4,'Drahy',[2823,1936.2,2811,1935.3],0])
k=lambda a:(round(a[0],1),round(a[1],1))
cnt=collections.Counter(k(q[3][j:j+2]) for q in r if q[0] in cls for j in range(0,len(q[3]),2))
G=collections.defaultdict(set)
for i,q in enumerate(r):
    if q[0] in cls:
        for j in range(0,len(q[3])-3,2):
            a,b=q[3][j:j+2],q[3][j+2:j+4]
            for X in range(math.floor(min(a[0],b[0])/60)-0,math.floor(max(a[0],b[0])/60)+1):
                for Y in range(math.floor(min(a[1],b[1])/60),math.floor(max(a[1],b[1])/60)+1):G[X,Y].add((i,j))
ins=collections.defaultdict(list);n=0
for i,q in enumerate(r):
    if q[0] not in cls:continue
    for e,st in((0,1),(-2,0)):
        p=q[3][e:e+2] if e==0 else q[3][-2:]
        if cnt[k(p)]>1:continue
        best=(1e9,)
        for X in(-1,0,1):
            for Y in(-1,0,1):
                for (m,j) in G[math.floor(p[0]/60)+X,math.floor(p[1]/60)+Y]:
                    if m==i:continue
                    a,b=r[m][3][j:j+2],r[m][3][j+2:j+4];dx,dz=b[0]-a[0],b[1]-a[1];L=dx*dx+dz*dz
                    if L<.01:continue
                    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/L));x,z=a[0]+t*dx,a[1]+t*dz;D=math.hypot(p[0]-x,p[1]-z)
                    if D<best[0]:best=(D,m,j,t,x,z)
        if best[0]<8 and q[0]!='service' or best[0]<4:
            D,m,j,t,x,z=best;ins[m].append((j,t,x,z));n+=1
            if e==0:q[3][:0]=[x,z]
            else:q[3]+=[x,z]
            if e==0:ins[i]=[(a+2,b,c,g) for a,b,c,g in ins[i]]
            if abs(p[0]+3300)<150 and 850<p[1]<1150:print(q[:3],p,round(D,1),r[m][:3])
for m,l in ins.items():
    for j,t,x,z in sorted(l,reverse=True):
        if 0<t<1:r[m][3][j+2:j+2]=[x,z]
json.dump(d,open('sit2.json','w'));print('napojeno',n)
