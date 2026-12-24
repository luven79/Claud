exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
DB=json.load(open(Z+'zlin.json'))['b'];st=json.load(open(S+'stl.json'));o=[]
for i,b in enumerate(DB):
    s=st.get(str(i),['?'])[0]
    if s not in('house','brick','panelak','obec','panel','bata','hbrick','cihl','kvp'):continue
    r=np.array(b[4][0]).reshape(-1,2);g=gr(r[:,0],r[:,1]);e=float(g.mean()-g.min())
    if e>2.35:o.append((round(e,1),i,s,*[round(float(v)) for v in r[g.argmin()]],*[round(float(v)) for v in r.mean(0)]))
o.sort(reverse=True);print(len(o),o[:40])
