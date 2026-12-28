import json
W,N,P=json.load(open('dkc.json'));j=lambda l:json.dumps(l,separators=(',',':'))
p=open('py/pr99.py').read();assert 'parkr' not in p
def R(a,b):
    global p
    assert p.count(a)==1,(a,p.count(a));p=p.replace(a,b)
R("else if(i===1401)st='parkh';","else if(i===1522||i===11811)st='parkr';   // parkoviště na střeše / na terase: auta a stání podle ortofota\\n  else if(i===1401)st='parkh';")
R("(st==='parkd'||st==='parkh')","(st==='parkd'||st==='parkh'||st==='parkr')");R("chlad|parkd|parkh)$/","chlad|parkd|parkh|parkr)$/");R("||st==='dlzl'||st==='parkh')return;","||st==='dlzl'||st==='parkh'||st==='parkr'||i===1367)return;")
R("if(D.b[1401]&&","if(DOMY&&DOMY.v&&D.b[11811]&&D.b[11811][2]==='parking')delete DOMY.v[11811];if(D.b[1401]&&")
code='''r98("    }else if(st==='parkd'){","""    }else if(st==='parkr'){
      const K=i===1522,o2=buf(t,'plain'),Y=K?8.78:2.6,CW=C(K?'#a59d94':'#cfccc6'),TOP=C(K?'#77726f':'#d6d3cf'),PLO=C('#bfbfbc'),W8=C(K?'#dcdad4':'#f4f3f0'),O=K?[-773.6,528.7]:[2561.7,-86.2],U=K?[.3481,.9375]:[.2449,-.9695],V=K?[.9375,-.3481]:[.9695,.2449],
        P=(a,b)=>[O[0]+a*U[0]+b*V[0],O[1]+a*U[1]+b*V[1]],RR=(a,b,c,d)=>[[...P(a,c),...P(b,c),...P(b,d),...P(a,d)]],fl=(a,b,c,d,y,cl)=>roofPoly(o2,i,RR(a,b,c,d),y,cl),bx=(a,b,c,d,y0,y1,cl)=>{ringWalls(t,i,RR(a,b,c,d),y0,y1,cl,'plain');fl(a,b,c,d,y1,cl)};
      ringWalls(t,i,rings,yb,Y,CW,'plain');roofPoly(o2,i,rings,Y,TOP);
      // stání po 2,5 m: [od, do, b0, b1]
      for(const [a0,a1,b0,b1] of K?[[1,34,14,18.6],[4.5,34,2.6,7.2]]:[[1.5,29.2,.3,5.3],[6.8,31.8,10.4,15.5],[36.6,49.1,10.4,15.5],[6.8,49.1,15.7,20.8],[3.2,49.6,27.2,32.3]]){if(!K)fl(a0,a1,b0,b1,Y+.012,PLO);for(let a=a0;a<=a1+.1;a+=K?2.75:2.52)fl(a-.05,a+.05,b0,b1,Y+.024,W8)}
      if(!K){for(let b=4.5;b<21;b+=2.5)fl(62.3,67,b-.05,b+.05,Y+.024,W8);
        // bílé oplechování a zábradlí po obvodu kromě vjezdu od severovýchodu
        const r=rings[0],n=r.length/2;for(let k=0;k<n;k++){const e=(k+1)%n,ax=r[2*k],az=r[2*k+1],bx2=r[2*e],bz=r[2*e+1],L=Math.hypot(bx2-ax,bz-az),mx=(ax+bx2)/2,mz=(az+bz)/2;if(L<2||mx>2604&&mz<-120)continue;const f=facade(t,i,ax,az,bx2,bz,Y);f.q(0,L,.98,1.04,0,'#8f9496');f.q(0,L,.5,.53,0,'#8f9496');for(let s=0;s<=L;s+=1.5)f.q(s,s+.05,0,1,0,'#8f9496')}
        for(const q of [[2568.9,-114.7,2561.7,-86.2],[2561.7,-86.2,2593.9,-78.1]]){const f=facade(t,i,...q,-8.4);f.q(0,f.L,10.6,11.05,.05,'#e3e1dc')}}
      else{ // živé ploty na obou podélných okrajích, zídka na severu
        for(const [a0,a1,b0,b1,h] of [[1.5,35,.35,1.7,1.7],[2,34,19.1,20.1,1.15]])for(let a=a0;a<a1;a+=1.6){const e=Math.min(a1,a+1.62),hh=h*(.88+rnd(a*3.1+b0)*.24),g=rnd(a*1.7+b0)*.2;bx(a,e,b0+g*.4,b1-g*.5,Y,Y+hh,C(['#48592c','#3f5127','#51612f'][Math.floor(rnd(a*5.3)*3)]))}
        bx(-.1,.25,0,20,Y,Y+.45,CW)}
      const RO=Math.atan2(V[0],V[1]);for(const [x,z,c] of K?@P@:@W@)DECK_CARS.push([x,z,RO+(rnd(x*7+z)<.5?Math.PI:0),c,Y+.02]);
      if(!K)for(const [x,z,c] of @N@)DECK_CARS.push([x,z,Math.atan2(U[0],U[1])+Math.PI,c,Y+.02]);
'''.replace('@P@',j(P)).replace('@W@',j(W)).replace('@N@',j(N))
R('r98("    }else if(st===\'parkd\'){","""    }else if(st===\'parkh\'){',code+"    }else if(st==='parkh'){")
G=[[178.4,-99.7,4],[180.9,-99.7,1],[190,-99.7,5],[185.2,-88.8,0],[189.9,-88.8,5],[173.8,-63.8,2],[176.3,-63.8,0],[183.5,-63.8,0],[193.3,-63.8,1],[198.1,-63.8,2],[203.3,-63.8,1]]
H_=[[171.2,-95.1,0],[171.2,-92.5,2],[171.2,-87.6,3],[171.2,-84.6,5],[171.2,-82,0],[171.2,-79.4,0],[171.2,-72.4,2],[171.2,-69.6,4]]
p+='''# paluba Zlatého jablka: rampa se šikmou stříškou, čáry stání a auta podle ortofota a laseru (dřív náhodné řady)
r98("for(const [z,x0,x1] of [[-71.6,187,203],[-77.2,184,200]])for(let k=0;k<6;k++){const a=x0+(x1-x0)*k/6,b=x0+(x1-x0)*(k+1)/6;BX(a,b,z-.12,z+.12,DK,DK+2.3-k*.24,C('#dc5230'))}","""{const ro=(a,b,c,d,y,e,cl,n)=>{const q=[[a,y,c],[b,e,c],[b,e,d],[a,y,d]];tri(o9,i,q[0],q[1],q[2],cl,n);tri(o9,i,q[0],q[2],q[3],cl,n)},yA=DK+2.45,yB=DK+1.25,RS=C('#d9bd97');
        ro(178,192,-86.4,-79,yA,yB,RS,[0,1,0]);BX(177.8,178,-86.5,-78.9,DK,yA+.1,C('#b9a283'));ro(192,201,-86.4,-79,DK+.03,DK+.03,C('#4c4844'),[0,1,0]);
        for(const z of [-86.55,-78.95])for(let k=0;k<8;k++){const a=178+k*2.95,b=a+2.95,y=DK+Math.max(.9,2.75-(a-178)*.093);BX(a,b,z-.1,z+.1,DK,y,C('#dc5230'))}
        for(let k=0;k<3;k++)BX(201.6,201.8,[-88.6,-78.9,-77.9][k],[-86.5,-77.9,-76.9][k],DK,DK+.9,C('#dc5230'));
        const ln=(a,b,c,d)=>ro(a,b,c,d,DK+.025,DK+.025,C('#efe9dc'),[0,1,0]);for(const [x0,x1,z0,z1] of [[178,202,-91.2,-86.9],[178,202,-78.6,-73.6],[172.6,213,-66.4,-61.6],[176,232,-102.2,-97.4]])for(let x=x0;x<x1;x+=2.45)ln(x-.05,x+.05,z0,z1);for(const [x0,x1,z0,z1] of [[168.9,173.4,-96.4,-68],[208.6,213.4,-91,-65]])for(let z=z0;z<z1;z+=2.6)ln(x0,x1,z-.05,z+.05)}""")
r98("if(!free(x,zz)||rnd(x*.37+zz*.71+3)>.62)continue;DECK_CARS.push([x,zz,rnd(x+zz)<.5?0:Math.PI,Math.floor(rnd(x*1.9+zz*.3)*8),DK])}}","}\\n       for(const [x,z,c] of @G@)DECK_CARS.push([x,z,rnd(x+z)<.5?0:Math.PI,c,DK]);for(const [x,z,c] of @H@)DECK_CARS.push([x,z,rnd(x+z)<.5?Math.PI/2:-Math.PI/2,c,DK])}")
'''.replace('@G@',j(G)).replace('@H@',j(H_))
p+='''# hala u parkoviště (1367): šest pásových světlíků místo vymyšlených krabic
r98("    {const rs=ROOFSIGN.find(","    if(i===1367)for(let k=0;k<6;k++){const x=-387.9+k*4.98,z=-76.1-k*3.66,e=RFM.get(i),y=(e?e.y:ga+h)+.1;roofPoly(buf(t,'plain'),i,[[x-.45,z+.33,x+.45,z-.33,x+5.2,z+6.3,x+4.3,z+6.96]],y,C('#8f897c'))}\\n    {const rs=ROOFSIGN.find(")
'''
open('py/pr99.py','w').write(p)
