# r73: ortofoto bylo čtené o 0,75 m vedle (oprava platí jen pro laser) – objezdy a ručně odečtené plochy zpět na místo
def r95(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
import re as _re
_i=s.index('const OBJEZDY=[');_j=s.index('\n',_i)
s=s[:_j]+"""
// objezdy odečtené z ortofota: posun snímku −0,7 / +0,3 m
for(const o of OBJEZDY){const q=l=>{for(let k=0;k+1<l.length;k+=2){l[k]-=.7;l[k+1]+=.3}};q(o.c);(o.ker||[]).forEach(q);for(const l of [...o.isl||[],...(o.pl||[]).map(e=>e[1])])l.forEach(q);for(const l of o.ma||[])q(l);for(const l of o.zeb||[]){l[0]-=.7;l[1]+=.3;l[2]-=.7;l[3]+=.3}}"""+s[_j:]
r95("return [60.6+a*29.8/15,70.95" if False else "[60.6+a*29.8/15,70.95+a*.35/15+b*5.85/3]","[59.9+a*29.8/15,71.25+a*.35/15+b*5.85/3]")
r95("{const P=[-1909.5,727,-1901,724,-1885,717,-1883,716.4,-1879.8,725.6,-1881.4,728.2,-1890,731.5,-1902,735.5,-1907,734.5];","{const P=[-1909.5,727,-1901,724,-1885,717,-1883,716.4,-1879.8,725.6,-1881.4,728.2,-1890,731.5,-1902,735.5,-1907,734.5].map((v,k)=>k&1?v+.3:v-.7);")
r95("q4(-1885.4,718.1,-1881.7,727.4,.22)","q4(-1886.1,718.4,-1882.4,727.7,.22)")

# zlin 2. cerveny povrch: třída T. Bati před přechodem u parku (x −61 až −29, ortofoto)
r95("for(let k=0;k<15;k++)for(let j=0;j<3;j++){const f=(a,b)=>[59.9+a*29.8/15,71.25+a*.35/15+b*5.85/3]","for(const [X0,Z0] of [[59.9,71.25],[-60.9,68.15]])for(let k=0;k<15;k++)for(let j=0;j<3;j++){const f=(a,b)=>[X0+a*(X0>0?29.8:32)/15,Z0+a*(X0>0?.35:.6)/15+b*(X0>0?5.85:6.9)/3]")
# osa rozdělená na úseky s různou šířkou (w = pole)
r95("if(c)r[0]=c;if(w)r[1]=w;S.forEach((s,k)=>{const q=k?[r[0],r[1],r[2],s]:r;","const W=Array.isArray(w)?w:null;if(c)r[0]=c;if(w)r[1]=W?W[0]:w;S.forEach((s,k)=>{const q=k?[r[0],W?W[k]:r[1],r[2],s]:r;")
# vedlejší ulice na západě a v Rackové: obrubník a chodník jen na straně, kde je na ortofotu (klíč o)
r95("if(cl!=='tertiary'&&inRK(l[0],l[1]))return;","const rkO=cl!=='tertiary'&&inRK(l[0],l[1]);if(rkO&&!D.r[ri].swo)return;")
r95("if(mx>SQR.x0-6&&mx<SQR.x1+6&&mz>SQR.z0-6&&mz<SQR.z1+10)continue;\n          if(ri===2326","if(mx>SQR.x0-6&&mx<SQR.x1+6&&mz>SQR.z0-6&&mz<SQR.z1+10)continue;if(rkO&&!SWJ(S0+tm,sd)){if(pe)vq(...pe);pe=null;continue}\n          if(ri===2326")
