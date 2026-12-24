import json
V={r[0]:r for r in json.load(open('vyska_pred.json'))};K={}
skip={13892,1528,2843,2844,2836,2840,3298,3305,3310,3359,3360,3270,3271,3259,2621,2924,3208,11330,11331,11332,4105,3282,2868,2869,3202,3203,1380,1374,1413,2543}
for o in json.load(open('ray2.json')):
    i,st,nm,n,d,m,L,_,x,z=o
    if abs(d)<1.8 or i in skip or i not in V:continue
    ga=L-V[i][3];f=(L-ga)/(m-ga);K[i]=round(min(1.55,max(.6,f)),2)
K.update({2868:1.45,2869:1.15,2543:1.06});K.pop(2856,0);K.pop(2857,0)
print(len(K),K)
open('py/pr40e.py','w').write('''# ručně dělané domy: svislý rozměr dotažený na střechu změřenou laserem (YK = činitel výšky nad terénem)
rep("function classify(b,i,bh){const S=classify0(b,i,bh),r=mroof(i);","const YK='''+json.dumps(K,separators=(',',':')).replace('"','')+''';\\nfunction classify(b,i,bh){const S=classify0(b,i,bh),r=mroof(i);if(r&&r.t!==7&&(S.st==='zhip'||S.st==='nam'||S.st==='cihl')){let g=0;const o=b[4][0];for(let j=0;j<o.length;j+=2)g+=H0(o[j],o[j+1]);const h=r.y-g/(o.length/2)-(S.st==='zhip'?0:.35);if(h>2.6&&h<40){const n=Math.max(1,Math.round(h/3.2));return {...S,h,floors:n,fh:h/n}}}")
rep("t0buf=buf(t,'plain');\\n","t0buf=buf(t,'plain');const YS=YK[i]?{}:null,YN=[signs.length,nums.length];if(YS)for(const k in t)YS[k]=t[k].p.length;\\n")
rep("    for(const k in t)if(t[k].p.length>24000)stash(t[k]);","""    if(YS){const f=YK[i],s=y=>y>ga?ga+(y-ga)*f:y;for(const k in t){const p=t[k].p;for(let q=(YS[k]||0)+1;q<p.length;q+=3)p[q]=s(p[q])}
      for(let q=YN[0];q<signs.length;q++)signs[q].y=s(signs[q].y);for(let q=YN[1];q<nums.length;q++)nums[q].y=s(nums[q].y);blds[i].h*=f;const e=RFM.get(i);if(e)e.y=s(e.y)}
    for(const k in t)if(t[k].p.length>24000)stash(t[k]);""")
# laboratorní centrum FT: 4 podlaží po 4,15 m a střešní podlaží 3 m; obchodní dům: devět podlaží, střecha 37 m nad terénem
rep("st==='lcft'){floors=4;fh=3.3;h=13.2}","st==='lcft'){floors=4;fh=4.65;h=18.6}")
rep("n,ga+3.3*k-.35,ga+3.3*k,CO)","n,ga+4.65*k-.4,ga+4.65*k,CO)")
rep("ringWalls(t,i,[q],yt,yt+2.4,C('#55565a'),'plain');roofPoly(pl,i,[q],yt+2.4,DARK);","ringWalls(t,i,[q],yt,yt+3.05,C('#55565a'),'plain');roofPoly(pl,i,[q],yt+3.05,DARK);")
rep("st==='odz'){floors=9;fh=3.4;h=30.2}","st==='odz'){floors=9;fh=4.04;h=36.9}")
rep("'cw',3,0,(yt-ga-4.6)/3.4)","'cw',3,0,8)")
# zadní přízemní obchody za parkovacím domem: 8,4 m; žlutý funkcionalistický dům: vysoké jen západní křídlo, zbytek přízemí
rep("st==='zjshop'){floors=1;fh=4.4;h=5.1}","st==='zjshop'){floors=1;fh=8.1;h=8.1}")
rep("else if(st==='yfunc2')blk(rings,yt,WHITE,'yfun',3.6,3.2);","else if(st==='yfunc2'){blk([[65.5,8.1,46.6,7.7,49,24,65.5,23.5]],yt,WHITE,'yfun',3.6,3.2);const R2=[[65.5,8.1,65.5,23.5,69.1,23.4,86,24.3,91.8,24.6,92.8,10.4,80.7,10.1]];ringWalls(t,i,R2,yb,ga+5.6,C('#e9e6dd'),'plain');roofPoly(buf(t,'plain'),i,R2,ga+5.6,DARK)}")
# Dlouhá 74: severní díl má celou výšku; obchody u Dlouhé před vysokým domem jsou přízemní
rep("if(i===2868){V(o,-1,4.6,MG)","if(i===2868){V(o,-1,14.2,MG)")
rep("st==='dlred'){floors=4;fh=3;h=4.4+3*3}","st==='dlred'){floors=1;fh=4.5;h=4.5}")
# broskvový dům za černým domem: 14 m, ne tři podlaží
rep("houseW(t,i,rings,yb,ga,ga+8.4,C('#cc9c74'),3.1);ringWalls(t,i,rings,ga+8.32,ga+8.5,C('#e6e2da'),'plain');roofPoly(ro,i,rings,ga+8.42,C('#8a8781'));","houseW(t,i,rings,yb,ga,ga+13.8,C('#cc9c74'),3.1);ringWalls(t,i,rings,ga+13.72,ga+13.95,C('#e6e2da'),'plain');roofPoly(ro,i,rings,ga+13.82,C('#8a8781'));")
# 51. budova Svitu: jednotný blok, střecha 6,7 m nad úrovní náměstí Míru
i0=s.index("          // vysoký černý objem jen v západní části půdorysu");i1=s.index("        if(i===3760){",i0)
s=s[:i0]+"""          // jednotný tmavý blok, tři řady oken, střecha rovná v celé délce (laser 6,7 m nad náměstím Míru, ortofoto)
          ringWalls(t,i,rings,yb,6.4,C('#2f2f31'),'plain');ringWalls(t,i,rings,6.4,6.8,C('#4a4a4d'),'plain');roofPoly(buf(t,'plain'),i,rings,6.65,C('#55555a'));blds[i].h=6.8-ga;
          const oo=rings[0],ccw=Math.sign(area(oo));for(let j=0;j<oo.length;j+=2){let A=[oo[j],oo[j+1]],B2=[oo[(j+2)%oo.length],oo[(j+3)%oo.length]];const L=Math.hypot(B2[0]-A[0],B2[1]-A[1]);if(L<6)continue;
            const mx=(A[0]+B2[0])/2,mz=(A[1]+B2[1])/2;let R=fr(A[0],A[1],B2[0]-A[0],B2[1]-A[1]);const [tx,tz]=R.W(L/2,.6);let ins=false;for(let a=0,b9=oo.length-2;a<oo.length;b9=a,a+=2)if((oo[a+1]>tz)!==(oo[b9+1]>tz)&&tx<(oo[b9]-oo[a])*(tz-oo[a+1])/(oo[b9+1]-oo[a+1])+oo[a])ins=!ins;
            if(!ins)R=fr(B2[0],B2[1],A[0]-B2[0],A[1]-B2[1]);for(const y of [-3.2,.1,3.4])for(let x=1.6;x<L-1.4;x+=3)if(y-ga>.4)wn(R,0,x-1.1,x+1.1,y-ga,y+2.2-ga,'#1c1c1e','#4a565e',1)}}
"""+s[i1:]
# Díly u nemocnice: vysoké je jádro 11332, vedle jsou přízemní; zadní pavilon 5. ZŠ má 3 podlaží; hala nádraží Zlín střed
rep("for(const [,d,,pr] of HROBY){","""for(const [q,st,y] of [[11330,'hbrick',3.9],[11331,'hbrick',2.2],[4105,'bata',6.4],[3270,'cihl',32.4],[3271,'cihl',32.8],[2836,'nam',9.4],[2840,'nam',10.4]]){const b=D.b[q];if(b){b[7]=st;b[5]=0;SPL.set(q,{t:1,y,k:0})}}
{const j=D.b.length,c=[-627,12.6],P=(a,w)=>[c[0]+.925*a+.38*w,c[1]-.38*a+.925*w];D.b.push([8,0,'house',null,[[...P(-4.5,-7.5),...P(4.5,-7.5),...P(4.5,4.5),...P(-4.5,4.5)]],2,1,'house']);SPL.set(j,{t:2,y:-2.2,k:.23})}
for(const [,d,,pr] of HROBY){""")
rep("roofPoly(buf(t,'plain'),i,rings,ga+Y(4.6),C('#6a6862'));blk(R,-.2","roofPoly(buf(t,'plain'),i,rings,ga+Y(4.6),C('#6a6862'));{const q9=[rings[0].map((v,k)=>(k%2?cz:cx)+(v-(k%2?cz:cx))*.76)];ringWalls(t,i,q9,ga+4,ga+11,C(WC),'plain');roofPoly(buf(t,'plain'),i,q9,ga+11,C('#5e5d59'))}blk(R,-.2")
rep("ringWalls(t,i,rings,ys,yt,col,'win',3.2,0,3);","ringWalls(t,i,rings,ys,yt,col,'win',3.2,0,Math.max(1,S.floors-1));")
rep("yT=Y?6:5.6","yT=Y?11.5:14.8")
rep("wall(ro,i,...a,...b,yb,yT,col,0,0,0,0)}","wall(ro,i,...a,...b,yb,yT,col,0,0,0,0);const a2=F.p(0,.05),b2=F.p(F.L,.05),y2=Y?6:5.6;wall(buf(t,'winh'),i,...a2,...b2,y2,yT,col,0,Math.round(F.L/3.6),0,Math.round((yT-y2)/3.2))}")
# nádraží: přízemní budova 4,8 m
rep("st==='nadrazi'){floors=2;fh=4;h=8.8}","st==='nadrazi'){floors=1;fh=4.6;h=4.6}")
# mrakodrap (střecha 70,6 m nad úrovní náměstí) a budova 103 (22,7 m)
rep("if(DOMY&&DOMY.v)for(","if(D.b[1399])D.b[1399][0]=64.8;if(D.b[867])D.b[867][0]=19.5;if(DOMY&&DOMY.v)for(")
''')
