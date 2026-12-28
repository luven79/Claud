# r74: skutečné postavy (tělo a oblečení MakeHuman, CC0) s chůzí z matic kostí; soubory zlin_lide.bin/.webp, záložně dosavadní postavy
def r96(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r96("function updatePeds(dt){","""/* ---------- skutečné postavy: 12 lidí (MakeHuman, CC0), 24 snímků chůze uložených jako matice kostí v textuře ---------- */
const LIDE_T=[.0,.25,.3,1,.3,.0,1,.25,.35,1,.35,1];   // jak silně se u kusu obleku smí měnit barva (1 = jen svršek, kalhoty zůstanou)
async function realniLide(){if(!PEDS||!R.capabilities.isWebGL2||/[?&]nolide/.test(location.search))return;
  const im=async(f,sc)=>{const r=await fetch(f);if(!r.ok)throw new Error(f);const b=await r.blob();return createImageBitmap(b,Object.assign({colorSpaceConversion:'none',premultiplyAlpha:'none'},sc||{}))};
  const [bf,ba,bn]=await Promise.all([fetch('zlin_lide.json').then(r=>{if(!r.ok)throw new Error('lidé '+r.status);return r.json()}).then(z64),im('zlin_lide.webp',touch?{resizeWidth:1024,resizeHeight:1536,resizeQuality:'high'}:null),touch?null:im('zlin_lide_n.webp')]);
  const n=new DataView(bf).getUint32(4,true),HD=JSON.parse(new TextDecoder().decode(new Uint8Array(bf,8,n))),O=8+n,NP=HD.p.length,NF=HD.nf,NB=HD.nb;
  const tex=i=>{const t=new T.Texture(i);t.flipY=false;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=touch?2:8;t.needsUpdate=true;return t},MAP=tex(ba),NOR=bn?tex(bn):null;
  // matice kostí: řádek = postava × snímek, sloupec = kost × 3 řádky matice
  const W=NB*3,Hh=NP*(NF+1),BD=new Float32Array(W*Hh*4);HD.p.forEach((q,k)=>BD.set(new Float32Array(bf.slice(O+q.a,O+q.a+(NF+1)*NB*48)),k*(NF+1)*W*4));
  const BT=new T.DataTexture(BD,W,Hh,T.RGBAFormat,T.FloatType);BT.minFilter=BT.magFilter=T.NearestFilter;BT.generateMipmaps=false;BT.needsUpdate=true;
  const VS=`attribute vec4 aB;attribute vec4 aW;attribute vec4 aPh;uniform highp sampler2D uB;uniform int uP;
mat4 kost(int b,int f){int x=b*3,y=uP*${NF+1}+f;vec4 a=texelFetch(uB,ivec2(x,y),0),c=texelFetch(uB,ivec2(x+1,y),0),d=texelFetch(uB,ivec2(x+2,y),0);return mat4(a.x,c.x,d.x,0.,a.y,c.y,d.y,0.,a.z,c.z,d.z,0.,a.w,c.w,d.w,1.);}
mat4 kosti(int f){return kost(int(aB.x),f)*aW.x+kost(int(aB.y),f)*aW.y+kost(int(aB.z),f)*aW.z+kost(int(aB.w),f)*aW.w;}
mat4 kuze(){if(aPh.x<0.)return kosti(${NF});float t=fract(aPh.x)*${NF}.;int a=int(t);return kosti(a)*(1.-fract(t))+kosti((a+1)%${NF})*fract(t);}
`;
  const mesh=[];HD.p.forEach((q,k)=>{const uP={value:k},uB={value:BT},uT={value:LIDE_T[k]||0};
    const mat=new T.MeshPhongMaterial({map:MAP,alphaTest:.42,side:T.DoubleSide,shininess:9,specular:C('#1a1a1a')});if(NOR){mat.normalMap=NOR;mat.normalScale.set(1,-1)}
    mat.onBeforeCompile=sh=>{sh.uniforms.uP=uP;sh.uniforms.uB=uB;sh.uniforms.uT=uT;
      sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\\nattribute float aD;varying vec4 vTn;varying float vD;'+VS)
        .replace('#include <beginnormal_vertex>','mat4 mK=kuze();vTn=aPh;vD=aD;vec3 objectNormal=mat3(mK)*normal;')
        .replace('#include <begin_vertex>','vec3 transformed=(mK*vec4(position,1.)).xyz;');
      sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\\nvarying vec4 vTn;varying float vD;uniform float uT;')
        .replace('#include <map_fragment>',`#include <map_fragment>
if(vD<.5){vec2 q=fract(vUv*vec2(2.,6.));bool ob=q.x<.5;q.x*=2.;float m=uT<.9?uT:(ob&&(q.y<.415||q.x>.755)?.85:0.);if(!ob)m=0.;float l=dot(diffuseColor.rgb,vec3(.35,.5,.15));diffuseColor.rgb=mix(diffuseColor.rgb,vTn.yzw*min(1.35,l*1.55+.1),m*step(.02,vTn.y));}
else if(vD>2.5)diffuseColor.rgb*=.8+.5*fract(vTn.y*7.3);
diffuseColor.rgb=pow(diffuseColor.rgb,vec3(1.18));`)};
    mat.customProgramCacheKey=()=>'lide'+(NOR?1:0);
    const dm=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});dm.onBeforeCompile=sh=>{sh.uniforms.uP=uP;sh.uniforms.uB=uB;sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\\n'+VS).replace('#include <begin_vertex>','vec3 transformed=(kuze()*vec4(position,1.)).xyz;')};dm.customProgramCacheKey=()=>'lideD';
    const L=q.v.map(([vo,nv,io,ni],lod)=>{const cap=lod?Math.ceil(PEDS.N/NP)+2:touch?4:14,ib=new T.InterleavedBuffer(new Int16Array(bf.slice(O+vo,O+vo+nv*24)),12),i8=new T.InterleavedBuffer(new Int8Array(bf.slice(O+vo,O+vo+nv*24)),24),u8=new T.InterleavedBuffer(new Uint8Array(bf.slice(O+vo,O+vo+nv*24)),24),u16=new T.InterleavedBuffer(new Uint16Array(bf.slice(O+vo,O+vo+nv*24)),12);
      const g=new T.BufferGeometry(),pp=new Float32Array(nv*3),dd=new Uint8Array(nv);for(let i=0;i<nv;i++){for(let c=0;c<3;c++)pp[i*3+c]=ib.array[i*12+c]/8000;dd[i]=ib.array[i*12+3]}
      const po=(a,st,o,c)=>{const r=new a.constructor(nv*c);for(let i=0;i<nv;i++)for(let e=0;e<c;e++)r[i*c+e]=a[i*st+o+e];return r};
      g.setAttribute('position',new T.BufferAttribute(pp,3));g.setAttribute('aD',new T.BufferAttribute(dd,1));g.setAttribute('normal',new T.BufferAttribute(po(i8.array,24,8,4),4,true));g.setAttribute('uv',new T.BufferAttribute(po(u16.array,12,6,2),2,true));g.setAttribute('aB',new T.BufferAttribute(po(u8.array,24,16,4),4));g.setAttribute('aW',new T.BufferAttribute(po(u8.array,24,20,4),4,true));
      g.setIndex(new T.BufferAttribute(new Uint16Array(bf.slice(O+io,O+io+ni*2)),1));const ph=new T.InstancedBufferAttribute(new Float32Array(cap*4),4);ph.setUsage(T.DynamicDrawUsage);g.setAttribute('aPh',ph);
      const m=new T.InstancedMesh(g,mat,cap);m.customDepthMaterial=dm;m.count=0;m.frustumCulled=false;m.castShadow=!(touch&&lod===0)||true;m.receiveShadow=true;m.cap=cap;scene.add(m);return m});
    mesh.push({L,krok:q.k})});
  for(const m of PEDS.meshes){scene.remove(m);m.geometry.dispose();m.material.dispose()}PEDS.meshes=[];PEDS.LD=mesh;PEDS.N=touch?90:300;console.log('skutečné postavy',NP,'druhů')}
const LIDE_B=[[0,0,0],['#2d3e5c'],['#8a2f2a'],['#d9d6cc'],['#3d5a3a'],['#c9a227'],['#26262b'],['#6b7f99'],['#a8506e'],['#5e4a3c'],['#9fb6c8'],['#7d8a72']].map((c,i)=>i?C(c[0]):new T.Color(0,0,0));
function lideKresli(S,dt){const LD=S.LD,nr=touch?9:28,f2=nr*nr;for(const e of LD)for(const m of e.L)m.count=0;
  S.list.forEach((p,k)=>{if(p.hid)return;const e=LD[k%LD.length],d2=(p.X-P.x)**2+(p.Z-P.z)**2+(P.fly?(P.y-p.y)**2:0);let m=e.L[d2<f2?0:1];if(m.count>=m.cap)m=e.L[1];if(m.count>=m.cap)return;const c=m.count++;
    PQ.setFromAxisAngle(PUP,p.an);PM.compose(PV.set(p.X,p.y,p.Z),PQ,PS.set(p.sc,p.sc,p.sc));m.setMatrixAt(c,PM);const a=m.geometry.attributes.aPh.array,b=LIDE_B[(k*7+(k/LD.length|0)*5)%LIDE_B.length];p.cy=((p.cy===undefined?k*.37%1:p.cy)+p.v*dt/(e.krok*p.sc))%1;a[c*4]=p.cy;a[c*4+1]=b.r;a[c*4+2]=b.g;a[c*4+3]=b.b});
  for(const e of LD)for(const m of e.L){m.visible=m.count>0;m.instanceMatrix.needsUpdate=true;m.geometry.attributes.aPh.needsUpdate=true}}
function updatePeds(dt){""")
r96("const cnt=S.meshes.map(()=>0);\n","const cnt=S.meshes.map(()=>0),LD=S.LD;\n")
r96("if((x-P.x)**2+(z-P.z)**2>165*165){pedSpawn(p,true);return}\n    const mi=","p.hid=0;if((x-P.x)**2+(z-P.z)**2>165*165){pedSpawn(p,true);p.hid=1;return}\n    if(LD){const y=groundP(x,z,q.off);p.y=p.y===undefined||Math.abs(p.y-y)>1.2?y:p.y+(y-p.y)*Math.min(1,dt*9);const a=Math.atan2(ux*p.dir,uz*p.dir);if(p.an===undefined||p.y===y)p.an=a;else{let d=a-p.an;d-=Math.round(d/6.28319)*6.28319;p.an+=d*Math.min(1,dt*7)}p.X=x;p.Z=z;return}\n    const mi=")
r96("  S.meshes.forEach((m,i)=>{m.count=cnt[i];","  if(LD){lideKresli(S,dt);return}\n  S.meshes.forEach((m,i)=>{m.count=cnt[i];")
r96("initBushes();initPeds();","initBushes();initPeds();setTimeout(()=>realniLide().catch(e=>console.warn('postavy: zůstávají jednoduché',e.message)),600);")
r96("v:.95+Math.random()*.7","v:.9+Math.random()*.55")
# normálové mapy kreslených povrchů: spáry dlažby, cihly, tašky, římsy a rámy z textury → skutečný sklon plošky, reaguje na slunce i oblohu
r96("{vec3 Vd=pbC-vBP;float dP=length(Vd),","{vec3 nX=dFdx(vBP),nY=dFdy(vBP);${k==='dla'?'':k==='fas'?'\\n#ifdef USE_MAP\\nvec2 uX=dFdx(vUv),uY=dFdy(vUv);\\n#endif\\n':'float hL=dot(diffuseColor.rgb,vec3(.55,.32,-.37)),hX=dFdx(hL),hY=dFdy(hL);'}vec3 Vd=pbC-vBP;float dP=length(Vd),")
r96("vec3 Np=normalize(Ng+Tt*nn.x+Bb*nn.y);","""vec3 Np=normalize(Ng+Tt*nn.x+Bb*nn.y);
${NMAPA?k==='dla'?`{vec3 gr=-vec3(gPv.x,0.,gPv.y)*fP;Np=normalize(Np-gr);outgoingLight*=1.+dot(gr,pbS)*-.10;}`:`{${k==='fas'?`float hX=0.,hY=0.;
#ifdef USE_MAP
 if(rcs<.5){vec3 hw=vec3(.55,.32,-.37);float h0=dot(textureGrad(map,vUv,uX,uY).rgb,hw);float sx=max(1.,.022/max(length(nX),1e-5)),sy=max(1.,.022/max(length(nY),1e-5));vec4 tx=textureGrad(map,vUv+uX*sx,uX,uY),ty=textureGrad(map,vUv+uY*sy,uX,uY);hX=dot(tx.rgb,hw)-h0;hY=dot(ty.rgb,hw)-h0;hX*=smoothstep(.02,.07,abs(hX))/sx*step(.72,tx.a);hY*=smoothstep(.02,.07,abs(hY))/sy*step(.72,ty.a);}
#endif
`:''} vec3 r1=cross(nY,Ng),r2=cross(Ng,nX);float dt=dot(nX,r1);vec3 gr=sign(dt)*(hX*r1+hY*r2)/max(abs(dt),1e-7)*${({fas:'.11',zem:'.030',dum:'.030',dla:'.028',ter:'.012'}[k]||'.02')};
 float gl=length(gr);gr*=min(1.,.85/max(gl,1e-4))*fP*smoothstep(.0,.25,am);Np=normalize(Np-gr);outgoingLight*=1.+clamp(Np.y-Ng.y,-.5,.5)*.60*fP+dot(gr,pbS)*-.10;}`:''}""")
r96("const PBR_D=touch?[14,38]:[45,120];","const PBR_D=touch?[14,38]:[45,120],NMAPA=!/[?&]nonor/.test(location.search);")
r96("dla:'la=2.;sz=1.5;am=1.;'","dla:'la=2.;sz=1.5;am=.55;'")

# kůra: rýhy natáčejí plošku ke slunci a od něj (sklon z rozdílu dvou vzorků napříč kmenem)
r96("vBk=vec3(atan(normal.z,normal.x),position.y*length(instanceMatrix[1].xyz),instanceMatrix[3][0]);","vBk=vec3(atan(normal.z,normal.x),position.y*length(instanceMatrix[1].xyz),instanceMatrix[3][0]);vBt=normalize(mat3(viewMatrix)*vec3(-normal.z,0.,normal.x));",1)
r96("'#include <common>\\nvarying vec3 vBk;').replace(","'#include <common>\\nvarying vec3 vBk;varying vec3 vBt;').replace(")
r96("vBk=vec3(atan(normal.z,normal.x),position.y,0.);","vBk=vec3(atan(normal.z,normal.x),position.y,0.);vBt=normalize(mat3(modelViewMatrix)*vec3(-normal.z,0.,normal.x));")
r96("varying vec3 vBk;uniform sampler2D bkN;').replace(","varying vec3 vBk;varying vec3 vBt;uniform sampler2D bkN;').replace('/*PRELIN*/',`/*PRELIN*/\\n#if NUM_DIR_LIGHTS>0\\nif(fogDepth<45.){float h0=texture2D(bkN,vec2(vBk.x*.75+vBk.z,vBk.y*.16)).r*.6+texture2D(bkN,vec2(vBk.x*2.1,vBk.y*.55+vBk.z)).r*.4,h1=texture2D(bkN,vec2((vBk.x+.05)*.75+vBk.z,vBk.y*.16)).r*.6+texture2D(bkN,vec2((vBk.x+.05)*2.1,vBk.y*.55+vBk.z)).r*.4;\\n float sl=clamp((h1-h0)*9.,-1.2,1.2)*(1.-smoothstep(25.,45.,fogDepth)),ts=dot(vBt,directionalLights[0].direction);outgoingLight+=reflectedLight.directDiffuse*clamp(-sl*ts*1.3,-.8,.9);outgoingLight*=1.-abs(sl)*.22;}\\n#endif`).replace(")

r96("varying vec3 vPW;uniform vec3 uCam,sunDir;uniform sampler2D wn;').replace('#include <color_fragment>',`#include <color_fragment>\n{vec2 p=vPW.xz;float s1","varying vec3 vPW;uniform vec3 uCam,sunDir;uniform sampler2D wn;vec2 gPv=vec2(0.);').replace('#include <color_fragment>',`#include <color_fragment>\n{vec2 p=vPW.xz;float s1")
r96(" diffuseColor.rgb*=mix(1.,mix(${mode?'.62':'.8'},1.,jn)*(.92+.14*hv),fd);}}`)};mat.customProgramCacheKey=()=>'pav'"," {float w2=${mode?'.16':'.035'};vec2 bv=smoothstep(vec2(1.-w2),vec2(1.),f)-smoothstep(vec2(w2),vec2(0.),f)+(vec2(hv,fract(hv*7.7))-.5)*${mode?'.10':'.05'};gPv=${mode?'bv*.55':'(bv.x*vec2(1.,1.)+bv.y*vec2(1.,-1.))*.45'}*fd;vec2 fq=fwidth(q);gPv*=1.-smoothstep(w2*.8,w2*3.,max(fq.x,fq.y));}\n diffuseColor.rgb*=mix(1.,mix(${mode?'.62':'.8'},1.,jn)*(.92+.14*hv),fd);}}`)};mat.customProgramCacheKey=()=>'pav'")
# ---------- objemový vzduch ----------
# přízemní opar houstnoucí v údolí Dřevnice, světlo rozptýlené kolem lamp; na počítači navíc sluneční paprsky ze stínové mapy. Vypínač ?novol
r96("ULMP=new Float32Array((NLMP+1)*4);","ULMP=new Float32Array((NLMP+4)*4),VOL=!/[?&]novol/.test(location.search);")
r96("for(const k of ['lambert','phong'])T.ShaderLib[k].uniforms.uLmp={value:ULMP};","for(const k of ['lambert','phong','basic','standard','physical','points'])T.ShaderLib[k].uniforms.uLmp={value:ULMP};")
r96("uniform vec4 uLmp['+(NLMP+1)+'];');","""uniform vec4 uLmp['+(NLMP+4)+'];'+VZD);""")
r96("// pouliční lampy v noci: nejbližší","""// objemový vzduch: uLmp[N+1] = svislice v souřadnicích kamery + výška kamery nad dnem údolí, [N+2] = směr slunce + hustota u země, [N+3] = barva osvětleného oparu
const VZD=`
vec4 vzduch(vec3 p,vec3 fc){vec4 A=uLmp[LN+1],B=uLmp[LN+2],K=uLmp[LN+3];if(B.w<=0.)return vec4(0.);
 float L=min(length(p),2600.);vec3 V=normalize(p);float k=clamp(dot(V,A.xyz)*L/45.,-6.,6.),I=abs(k)<.002?L:L*(1.-exp(-k))/k,od=B.w*exp(-clamp(A.w,-20.,400.)/45.)*I,hz=min(1.-exp(-od),.72);
 float mu=max(dot(V,B.xyz),0.),ph=.30+1.1*pow(mu,5.)+1.3*pow(mu,40.);vec3 c=fc+K.rgb*ph*VSUN;
 return vec4(min(c,vec3(1.)),hz);}
vec3 lampVzduch(vec3 p){vec3 s=vec3(0.);float w=uLmp[LN].w;if(w<=0.||uLmp[LN+2].w<=0.)return s;float L=min(length(p),220.);vec3 V=normalize(p);
 for(int i=0;i<LN;i++){float e=uLmp[i].w;if(e<=0.)continue;vec3 c=uLmp[i].xyz;float b=dot(c,V),h2=max(dot(c,c)-b*b,.0);if(h2>110.||b<-9.)continue;
  // vzorky po délce paprsku v kuželi pod svítidlem, okraje do ztracena
  float t0=max(0.,b-8.5),t1=min(L,b+8.5),dt=(t1-t0)/NVZ.;if(dt<=0.)continue;float q=0.;
  for(int j=0;j<NVZ;j++){vec3 d=V*(t0+(float(j)+.5)*dt)-c;float d2=dot(d,d),dn=-dot(uLmp[LN].xyz,d)/sqrt(d2+.4);q+=(.05+smoothstep(.30,1.,dn))/(d2+3.5)*max(0.,1.-d2/105.);}
  s+=e*q*dt;}
 return vec3(1.,.74,.42)*s*w*VLMP;}
`.replace(/LN/g,'NLMPX');
// pouliční lampy v noci: nejbližší""")
r96("const NLMP=touch?5:12,","const NLMP=touch?5:12,VZG=VZD.replace(/NLMPX/g,NLMP).replace('VSUN',touch?'1.':'.55').replace('VLMP','.34').replace(/NVZ/g,touch?4:8),")
r96("+'];'+VZD);","+'];'+VZG);")
r96("""#ifndef TRANSP
 gl_FragColor.a=fogDepth;""","""{vec4 vz=vzduch(vLmpP,fogColor);gl_FragColor.rgb=mix(gl_FragColor.rgb,vz.rgb,vz.w);vec3 lz=lampVzduch(vLmpP);gl_FragColor.rgb+=lz*(1.-gl_FragColor.rgb);}
#ifndef TRANSP
 gl_FragColor.a=fogDepth;""")
# obloha: záře lamp proti nebi
r96("uniforms:{a:GU.skyA,b:GU.skyB,uT:GU.time,sd:GU.sunTrue,dy:GU.day,mo:GU.moon,dk:GU.dusk},\n  vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',","uniforms:{a:GU.skyA,b:GU.skyB,uT:GU.time,sd:GU.sunTrue,dy:GU.day,mo:GU.moon,dk:GU.dusk,uLmp:{value:ULMP}},\n  vertexShader:'varying vec3 d;varying vec3 dV;void main(){d=normalize(position);vec4 q=modelViewMatrix*vec4(position,1.);dV=q.xyz;gl_Position=projectionMatrix*q;}',")
r96("fragmentShader:`uniform vec3 a,b,sd,mo;uniform float uT,dy,dk;varying vec3 d;","fragmentShader:`uniform vec4 uLmp[${NLMP+4}];${VZG}\nuniform vec3 a,b,sd,mo;uniform float uT,dy,dk;varying vec3 d;varying vec3 dV;")
r96(" gl_FragColor=vec4(col,1.);}`});\n const sky="," {vec4 vz=vzduch(normalize(dV)*2600.,b);col=mix(col,vz.rgb,vz.w*.8);vec3 lz=lampVzduch(normalize(dV)*220.);col+=lz*(1.-col);}\n gl_FragColor=vec4(col,1.);}`});\n const sky=")
r96("function nearLamps(){","""// hustota oparu: ráno po východu nejvíc, večer trochu, v poledne sotva znatelný, v noci lehký
function vzduchKrok(){const o=(NLMP+1)*4;if(!VOL){ULMP[o+7]=0;return}cam.updateMatrixWorld();const e=cam.matrixWorldInverse.copy(cam.matrixWorld).invert().elements,s=GU.sunTrue.value,el=DN.el,am=clock().sod<43200;
  ULMP[o]=e[4];ULMP[o+1]=e[5];ULMP[o+2]=e[6];ULMP[o+3]=cam.position.y+15;
  ULMP[o+4]=e[0]*s.x+e[4]*s.y+e[8]*s.z;ULMP[o+5]=e[1]*s.x+e[5]*s.y+e[9]*s.z;ULMP[o+6]=e[2]*s.x+e[6]*s.y+e[10]*s.z;
  const niz=sm(-6,3,el)*(1-sm(14,34,el)),d=.00022+(am?.00115:.00050)*niz+.00030*(1-sm(-8,0,el));ULMP[o+7]=d;
  const c=DNC.sunL[0].clone().lerp(DNC.sunL[1],sm(4,24,el)),q=.42*sm(-4,4,el)*(1-.55*sm(20,45,el));ULMP[o+8]=c.r*q;ULMP[o+9]=c.g*q;ULMP[o+10]=c.b*q}
function nearLamps(){""")
r96("updateTrain(dt);nearLamps();","updateTrain(dt);nearLamps();vzduchKrok();")
# počítač: paprsky – krokování od kamery přes obě stínové mapy, poloviční rozlišení, rozostření podle hloubky
r96("  const pass=(m,src,dst)=>{quad.material=m;","""  const v1=VOL?mk(4,4):null,v2=VOL?mk(4,4):null,NIC=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1,T.RGBAFormat);NIC.needsUpdate=true;
  const vol=VOL?new T.ShaderMaterial({uniforms:{t:{value:null},tf:ssao.uniforms.tf,cw:{value:new T.Matrix4()},m1:{value:new T.Matrix4()},m2:{value:new T.Matrix4()},s1:{value:null},s2:{value:null},sd:{value:new T.Vector3()},tm:{value:0},hu:{value:0}},vertexShader:VS,depthTest:false,depthWrite:false,
    fragmentShader:`#include <packing>
uniform sampler2D t,s1,s2;uniform vec2 tf;uniform mat4 cw,m1,m2;uniform vec3 sd;uniform float tm,hu;varying vec2 vUv;
float sv(vec3 w){vec3 q=(m1*vec4(w,1.)).xyz;vec2 e=abs(q.xy-.5)*2.;if(max(e.x,e.y)<.97)return step(q.z-.0008,unpackRGBAToDepth(texture2D(s1,q.xy)));
 q=(m2*vec4(w,1.)).xyz;e=abs(q.xy-.5)*2.;if(max(e.x,e.y)<.99)return step(q.z-.002,unpackRGBAToDepth(texture2D(s2,q.xy)));return 1.;}
void main(){float d=texture2D(t,vUv).a,sk=step(d,1.02);vec3 v=vec3((vUv*2.-1.)*tf,-1.);float D=sk>.5?170.:min(d,170.),kr=length(v);vec3 W=mat3(cw)*v,C=cw[3].xyz;
 float mu=max(dot(normalize(W),sd),0.),ph=.16+.9*pow(mu,4.)+1.2*pow(mu,24.),j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+tm),s=0.,p0=0.;
 for(int i=0;i<26;i++){float f=(float(i)+j)/26.,z=D*f*f;vec3 w=C+W*z;float dz=(D*2.*f/26.)*kr;s+=sv(w)*dz*exp(-clamp(w.y+15.,-20.,300.)/45.-z*.006);}
 gl_FragColor=vec4((1.-exp(-s*hu))*ph,sk>.5?170.:d,0.,1.);}`}):null;
  const pass=(m,src,dst)=>{quad.material=m;""")
r96("ssao.uniforms.px.value.set(1/W,1/H2);comp","if(VOL){v1.setSize(W>>1,H2>>1);v2.setSize(W>>1,H2>>1)}ssao.uniforms.px.value.set(1/W,1/H2);comp")
r96("comp.uniforms.ao.value=a1.texture;\n","""comp.uniforms.ao.value=a1.texture;
      const vk=VOL&&sun.shadow.map&&sun2.shadow.map&&DN.el>-1?sm(-1,4,DN.el):0;comp.uniforms.vk.value=vk;
      if(vk>0){const u=vol.uniforms,o=(NLMP+2)*4;u.cw.value.copy(cam.matrixWorld);u.m1.value.copy(sun.shadow.matrix);u.m2.value.copy(sun2.shadow.matrix);u.s1.value=sun.shadow.map.texture;u.s2.value=sun2.shadow.map.texture;u.sd.value.copy(GU.sunDir.value);u.hu.value=ULMP[o+3]*14;
        pass(vol,main,v1);ablur.uniforms.d.value.set(2/W,0);pass(ablur,v1,v2);ablur.uniforms.d.value.set(0,2/H2);pass(ablur,v2,v1);comp.uniforms.vo.value=v1.texture;comp.uniforms.vc.value.set(ULMP[o+4],ULMP[o+5],ULMP[o+6]).multiplyScalar(2.1)}else comp.uniforms.vo.value=NIC;
""")
r96("uniforms:{ao:{value:null},sd:{value:new T.Vector3()},t:","uniforms:{ao:{value:null},vo:{value:null},vk:{value:0},vc:{value:new T.Vector3()},sd:{value:new T.Vector3()},t:")
r96("fragmentShader:`uniform sampler2D t,b,b2,ao;uniform vec3 sd;uniform float bs,","fragmentShader:`uniform sampler2D t,b,b2,ao,vo;uniform vec3 sd,vc;uniform float vk,bs,")
r96("*.8;c+=bl*bs;","*.8;c+=bl*bs;\n if(vk>0.)c+=vc*vk*texture2D(vo,vUv).r*max(vec3(0.),1.-c*.8);")
# ---------- stromy: skutečné listí a jehličí (ez-tree, MIT) a kůra s normálovou mapou (Poly Haven, CC0) ----------
r96("const t=new T.CanvasTexture(c);t.anisotropy=ANI;return t})();\nfunction treeGeo(con)","""const t=new T.CanvasTexture(c);t.anisotropy=ANI;
  const ob=f=>fetch(f).then(r=>r.ok?r.blob():null).then(b=>b&&createImageBitmap(b,{colorSpaceConversion:'none'}));
  ob('zlin_listi.webp').then(im=>{if(!im)return;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,c.width,c.height);g.imageSmoothingQuality='high';g.drawImage(im,0,0,c.width,c.height);im.close();t.needsUpdate=true}).catch(()=>{});
  ob('zlin_kura.webp').then(im=>{if(!im)return;const k=new T.Texture(im);k.flipY=false;k.wrapS=k.wrapT=T.RepeatWrapping;k.minFilter=T.LinearMipmapLinearFilter;k.anisotropy=ANI;k.needsUpdate=true;KURA.k.value=k;KURA.z.value=1}).catch(()=>{});
  return t})();
function treeGeo(con)""")
r96("const LEAF=(()=>{","const KURA={k:{value:null},z:{value:0}};\nconst LEAF=(()=>{")
r96("sh.uniforms.bkN=GU.wn;\n","sh.uniforms.bkN=GU.wn;sh.uniforms.kuT=KURA.k;sh.uniforms.kuZ=KURA.z;\n")
r96("varying vec3 vBt;uniform sampler2D bkN;')","varying vec3 vBt;uniform sampler2D bkN,kuT;uniform float kuZ;')")
r96("if(fogDepth<45.){float h0=","if(kuZ>.5&&fogDepth<60.){vec3 kn=texture2D(kuT,vec2(vBk.x*.3183+vBk.z,vBk.y*.55+vBk.z)).rgb;vec2 kd=(kn.rg*2.-1.)*1.5*(1.-smoothstep(30.,60.,fogDepth));vec3 ld=directionalLights[0].direction;float ts=dot(vBt,ld)*kd.x+ld.y*kd.y*.5;outgoingLight+=reflectedLight.directDiffuse*clamp(ts*1.4,-.85,1.1);outgoingLight*=1.+kd.y*.18-dot(kd,kd)*.16;}\\nelse if(fogDepth<45.){float h0=")
r96("diffuseColor.rgb*=(.55+.9*smoothstep(.3,.7,a*.6+b*.4))","if(kuZ>.5)diffuseColor.rgb*=.42+1.12*texture2D(kuT,vec2(vBk.x*.3183+vBk.z,vBk.y*.55+vBk.z)).b;else diffuseColor.rgb*=.55+.9*smoothstep(.3,.7,a*.6+b*.4);diffuseColor.rgb*=vec3(1.)")
# smrk: hustší patra, větve v obloucích (nahoře vzhůru, dole převislé), tenké tmavé jádro
r96("const NL=touch?9:17,cone=new T.ConeGeometry(.25,2.45,7,3,true)","const NL=touch?15:24,cone=new T.ConeGeometry(.13,2.35,6,3,true)")
r96("m=touch?6:Math.round(11-4*f);","m=touch?Math.round(8-3*f):Math.round(12-5*f);")
r96("dr=.10+.24*r*(1-f*.6),hw=r*.36+.05,","dr=(.05+.30*r)*(1-f*1.5)*(.7+.6*rnd(k*5.1+L*2.3)),hw=r*.40+.05,")
r96("sh=.66+.3*f+.12*rnd(k+L*3.3);","sh=.62+.3*f+.16*rnd(k+L*3.3);")
r96("const c=document.createElement('canvas'),Q=touch?.5:1;c.width=1024*Q","const c=document.createElement('canvas'),Q=1;c.width=1024*Q")
# ---------- dodávky, náklaďáky a kola ve stojanech (munim-maps-vehicles, Apache-2.0) ----------
r96("async function realniLide(){","""const KOLA=[];
async function realneVozy(){if(!MV||/[?&]nolide/.test(location.search))return;const bf=await fetch('zlin_vozy.json').then(r=>{if(!r.ok)throw new Error('vozy '+r.status);return r.json()}).then(z64),n=new DataView(bf).getUint32(4,true),HD=JSON.parse(new TextDecoder().decode(new Uint8Array(bf,8,n))),O=8+n;
  // alfa barvy 0 = lak, který se přebarví
  const geo=(k,lak)=>{const [,vo,nv,io,ni]=HD.find(q=>q[0]===k),g=new T.BufferGeometry(),i16=new Int16Array(bf.slice(O+vo,O+vo+nv*16)),i8=new Int8Array(i16.buffer),u8=new Uint8Array(i16.buffer),P3=new Float32Array(nv*3),N3=new Float32Array(nv*3),C3=new Float32Array(nv*3),L=C(lak);
    for(let i=0;i<nv;i++){for(let c=0;c<3;c++){P3[i*3+c]=i16[i*8+c]/2000;N3[i*3+c]=i8[i*16+8+c]/120}const p=u8[i*16+15]<9;C3[i*3]=p?L.r:u8[i*16+12]/255;C3[i*3+1]=p?L.g:u8[i*16+13]/255;C3[i*3+2]=p?L.b:u8[i*16+14]/255}
    g.setAttribute('position',new T.BufferAttribute(P3,3));g.setAttribute('normal',new T.BufferAttribute(N3,3));g.setAttribute('color',new T.BufferAttribute(C3,3));g.setIndex(new T.BufferAttribute(new Uint16Array(bf.slice(O+io,O+io+ni*2)),1));return g};
  const V=[['van-delivery','#e9eaea'],['truck-box','#b9252b'],['van-delivery','#2f4f86'],['truck-box','#e6e7e6'],['van-delivery','#4a4e52']],mt=carLightMat();
  MV.trucks.forEach((m,i)=>{const [k,c]=V[i%V.length];m.geometry.dispose();m.geometry=geo(k,c);m.material=mt;m.userData.van=k[0]==='v'?1:0});
  // kola: u části míst ve stojanech, jen v okolí
  if(KOLA.length){const kb=['#2c5f8a','#8c2f2a','#30343a','#4d7a4a'].map(c=>{const m=new T.InstancedMesh(geo('bike-city',c),mt,touch?8:18);m.count=0;m.castShadow=true;m.frustumCulled=false;scene.add(m);return m});PEDS.kola={m:kb,x:1e9,z:1e9}}
  console.log('skutečné dodávky a kola, stojanů',KOLA.length)}
function kolaKresli(){const K=PEDS&&PEDS.kola;if(!K||Math.hypot(P.x-K.x,P.z-K.z)<8)return;K.x=P.x;K.z=P.z;const R2=touch?45:75,L=[];KOLA.forEach((q,i)=>{const d=Math.hypot(q[0]-P.x,q[1]-P.z);if(d<R2)L.push([d,i])});L.sort((a,b)=>a[0]-b[0]);for(const m of K.m)m.count=0;
  for(const [,i] of L){const [x,z,y,yaw]=KOLA[i];for(let k=0;k<5;k++){if(rnd(i*7.3+k*2.9)>.42)continue;const m=K.m[Math.floor(rnd(i*3.1+k*5.7)*4)];if(m.count>=m.instanceMatrix.count)continue;const o=(k-2)*.8+.16;TO.rotation.set(0,yaw+(rnd(i+k*1.7)<.5?0:Math.PI)+(rnd(k*9.1+i)-.5)*.12,.05,'YXZ');TO.position.set(x+Math.cos(yaw)*o,y+.02,z-Math.sin(yaw)*o);TO.scale.set(1,1,1);TO.updateMatrix();m.setMatrixAt(m.count++,TO.matrix)}}
  for(const m of K.m){m.visible=m.count>0;m.instanceMatrix.needsUpdate=true}}
async function realniLide(){""")
r96("const nr0=nearest(x,z),B=base(x,z,nr0.d<15?nr0.yaw:0);\n    for(let k=0;k<5;k++)","const nr0=nearest(x,z),B=base(x,z,nr0.d<15?nr0.yaw:0);KOLA.push([x,z,B.elements[13],nr0.d<15?nr0.yaw:0]);\n    for(let k=0;k<5;k++)")
r96("if(night)for(const sx of [-.78,.78]){M.lp.add(TO.matrix,sx,1.15,-3.8,1,.92,.8);M.lp.add(TO.matrix,sx,1.0,3.52,1,.05,.03)}","if(night){const vn=m.userData.van;for(const sx of [-.85,.85]){M.lp.add(TO.matrix,sx,vn===1?.95:1.0,vn===1?-3.0:vn===0?-4.4:-3.8,1,.92,.8);M.lp.add(TO.matrix,sx,1.0,vn===1?3.05:vn===0?4.4:3.52,1,.05,.03)}}")
r96("setTimeout(()=>realniLide()","{let po=0;const ck=()=>MV&&PEDS?realneVozy().catch(e=>console.warn('vozy: zůstávají jednoduché',e.message)):po++<120&&setTimeout(ck,1000);setTimeout(ck,900)}setTimeout(()=>realniLide()")
r96("nearLamps();vzduchKrok();","nearLamps();vzduchKrok();kolaKresli();")
r96('<p id="src">','<p id="src">Postavy: MakeHuman (CC0). Dodávky a kola: munim-maps-vehicles (Apache 2.0). Listí: ez-tree © 2024 Daniel Greenheck (MIT), kůra: Poly Haven (CC0) – <a href="LICENCE_MODELY.md">licence</a>. ')
# stíny domů z obou stran stěn: u paty a v koutech nezůstává osvětlená linka
r96("buildSurf();carSettle();furSettle();splitStatic();","buildSurf();carSettle();furSettle();scene.traverse(m=>{if(m.isMesh&&m.castShadow)for(const q of [].concat(m.material))if(!q.transparent&&q.side===T.FrontSide&&/^(glass|gplain)/.test(q.customProgramCacheKey?q.customProgramCacheKey():''))q.shadowSide=T.DoubleSide});splitStatic();")
# veřejný odkaz nedostane .bin, proto base64 v JSON
r96("const KOLA=[];","const z64=s=>{const b=atob(s),n=b.length,u=new Uint8Array(n);for(let i=0;i<n;i++)u[i]=b.charCodeAt(i);return u.buffer};\nconst KOLA=[];")
