exec(open('ray.py').read().split('for i,y in V:')[0]);O=[]
for i,y,st,nm in V:
    if len(y)<2:continue
    m=np.array([a[2] for a in y]);L=np.array([t(a[0],a[1]) for a in y]);d=m-L;O.append([i,st,nm,len(y),round(float(np.median(d)),1),round(float(np.median(m)),1),round(float(np.median(L)),1),round(float((np.abs(d)>2.5).mean()),2),round(y[0][0]),round(y[0][1])])
json.dump(O,open('ray2.json','w'));print(len(V),len(O),'v pořádku',sum(abs(o[4])<1.6 for o in O));O.sort(key=lambda o:(o[1],o[0]))
for o in O:
    if abs(o[4])>=1.8:print(*o)
