# vloží orez.json a nadst.json do pr93 (blok mezi značkami)
import json,re,os
S='/tmp/claude-0/s/296628641854/scratchpad/';p=S+'py/pr93.py';s=open(p).read();s=re.sub(r"# <OREZ>.*# </OREZ>\n",'',s,flags=re.S)
V=set(json.load(open(S+'orezv.json'))) if os.path.exists(S+'orezv.json') else set()
O=json.load(open(S+'orez.json'));O={k:[q for n,q in enumerate(v) if f'o{k}_{n}' not in V] for k,v in O.items()};O={k:v for k,v in O.items() if v};N=[q for q in json.load(open(S+'nadst.json')) if f'n{q[-1]}' not in V]
d=lambda x:json.dumps(x,separators=(',',':')).replace('"',"'")
OS='{'+','.join(k+':'+d(v) for k,v in O.items())+'}';NS=d([q[-1:]+q[4:6] for q in N])
s+=f'''# <OREZ>
# ručně dělané budovy podle laseru: OREZ = části, které jsou ve skutečnosti nižší [obdélník, výška, víko, stěny, barva]; NADS = vyšší části
r93("const YK={{867","""const OREZ={OS};
const NADS={NS};
const YK={{867""")
r93("const YS=YK[i]?{{}}:null,YN=","const YS=YK[i]||OREZ[i]?{{}}:null,FS={{}},YN=")
r93("if(YS)for(const k in t)YS[k]=t[k].p.length;","if(YS)for(const k in t){{YS[k]=t[k].p.length;FS[k]=t[k].f.length}}")
r93("    if(YS){{const f=YK[i],","    if(YS&&YK[i]){{const f=YK[i],")
r93("    for(const k in t)if(t[k].p.length>(touch?9000:24000))stash(t[k],k);","""    if(OREZ[i])for(const [rx,yl,cap,wl,cl] of OREZ[i]){{const E=[];for(let k=0;k<8;k+=2){{const ax=rx[k],az=rx[k+1],bx=rx[(k+2)%8],bz=rx[(k+3)%8],mx=(rx[0]+rx[4])/2,mz=(rx[1]+rx[5])/2,s=Math.sign((bx-ax)*(mz-az)-(bz-az)*(mx-ax));E.push(v=>s*((bx-ax)*(v[2]-az)-(bz-az)*(v[0]-ax)))}}
      const cut=(P,f)=>{{const A=[],B=[];for(let j=0;j<P.length;j++){{const a=P[j],b=P[(j+1)%P.length],u=f(a),v=f(b);(u>=0?A:B).push(a);if(u>0&&v<0||u<0&&v>0){{const q=u/(u-v),m=a.map((w,z)=>w+(b[z]-w)*q);A.push(m);B.push(m)}}}}return [A,B]}};
      for(const k in t){{const b=t[k],p0=YS[k]||0,n0=p0/3;if(b.p.length===p0)continue;const P=b.p.slice(p0),N=b.n.slice(p0),Q=b.c.slice(p0),U=b.u.slice(n0*2);b.p.length=b.n.length=b.c.length=p0;b.u.length=n0*2;b.f.length=FS[k]||0;
        const out=G=>{{for(let j=1;j+1<G.length;j++){{for(const v of [G[0],G[j],G[j+1]]){{b.p.push(v[0],v[1],v[2]);b.n.push(v[3],v[4],v[5]);b.c.push(v[6],v[7],v[8]);b.u.push(v[9],v[10])}}b.f.push(i)}}}};
        for(let q=0;q<P.length/9;q++){{let G=[];for(let v=q*3;v<q*3+3;v++)G.push([P[v*3],P[v*3+1],P[v*3+2],N[v*3],N[v*3+1],N[v*3+2],Q[v*3],Q[v*3+1],Q[v*3+2],U[v*2]||0,U[v*2+1]||0]);if(G.every(v=>v[1]<=yl+.02)||E.some(f=>G.every(v=>f(v)<=1e-4))){{out(G);continue}}
          for(const f of E){{const [A,B]=cut(G,f);if(B.length>2)out(B);G=A;if(G.length<3)break}}if(G.length>2){{const A=cut(G,v=>yl-v[1])[0];if(A.length>2)out(A)}}}}}}
      const ro=buf(t,'plain'),cc=C(cl),wc=C('#cdc8be');const n9=fillPoly(ro,cap,yl,cc,1);for(let q=0;q<n9;q++)ro.f.push(i);
      const mx=(rx[0]+rx[4])/2,mz=(rx[1]+rx[5])/2;for(const [ax,az,bx,bz,ya,yb] of wl){{const h=[mx-(ax+bx)/2,0,mz-(az+bz)/2],l=Math.hypot(bx-ax,bz-az)||1;let nx=-(bz-az)/l,nz=(bx-ax)/l;if(nx*h[0]+nz*h[2]<0){{nx=-nx;nz=-nz}}const a=[ax,yl-.05,az],b=[bx,yl-.05,bz];tri(ro,i,a,b,[bx,yb,bz],wc,[nx,0,nz]);tri(ro,i,a,[bx,yb,bz],[ax,ya,az],wc,[nx,0,nz])}}}}
    for(const k in t)if(t[k].p.length>(touch?9000:24000))stash(t[k],k);""")
r93("if(z>=0)castiKolo(CAST.slice(z+1))}}","""if(z>=0)castiKolo(CAST.slice(z+1));for(const [i,L,st] of NADS){{const b=D.b[i];if(!b||b[1]===99)continue;for(const [rg,y,,vy] of L){{const j=D.b.length,e=b.slice();e[3]='';e[4]=rg.map(r=>r.map(v=>v/10));e[5]=0;e[7]=st;D.b.push(e);SPC.set(j,i);KIM.set(j,KIX(i));STENA.set(j,i===1413?'#d9dcdd':STENA.get(i)||'#d6d1c6');if(BATA)BATA.set(j,{{full:1,m:null,ax:[]}});SPL.set(j,{{t:1,y:y/10,k:0}});CST.add(j)}}}}}}""")
# </OREZ>
'''
open(p,'w').write(s);print(len(O),len(N))
