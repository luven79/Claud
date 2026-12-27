# r68: asfaltové plochy (parkoviště, dvory) mají v mapě povrchů vlastní třídu 11
def r87(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
r87("if(c===ASFB)ASF[y*3750+k]=1","if(c===ASFB||c===5527130)ASF[y*3750+k]=1")
# okraj asfaltu a trávy: tmavý asfalt se nesmí přebarvit do fialova
r87("bP=(bc-t*vec3(.44,.59,.3))/max(1.-t,.35);","bP=(bc-t*vec3(.44,.59,.3))/max(1.-t,.35);bP=mix(bP,vec3(.33,.337,.353),smoothstep(-.01,.03,bP.b-bP.r));")
# chodník se u ústí vjezdu nepřeruší kvůli dvouma dotýkajícím se obloukům nároží (skutečná vozovka je vždy širší než 2,2 m)
r87("true,vVoz(l[n-2],l[n-1])]);if(!any)return [[l,zv,0,0]];","true,vVoz(l[n-2],l[n-1])]);if(!any)return [[l,zv,0,0]];{for(let a=1;a<P.length-1;a++)if(P[a][4]&&!P[a-1][4]){let b=a,L=0;while(b<P.length-1&&P[b][4]){L+=Math.hypot(P[b+1][0]-P[b][0],P[b+1][1]-P[b][1]);b++}if(!P[b][4]&&L<2.2&&!MB.length)for(let q=a;q<b;q++)P[q][4]=false;a=b}}")
