# ručně obkreslené plochy z podrobného ortofota: (výřez x0,z0,bodů/m) → světové souřadnice; výstup MAL=[[barva, výška, [ring]],…]
import math,json
MAL=[];HR2={};HRO={};NONE=[]
def vy(x0,z0,m):
    def p(col,lay,*a):MAL.append([col,lay,[round((x0 if k%2==0 else z0)+v/m,1) for k,v in enumerate(a)]])
    def kr(col,lay,cx,cz,r,rz=None,n=18):p(col,lay,*[c for k in range(n) for c in (cx+math.cos(k*2*math.pi/n)*r,cz+math.sin(k*2*math.pi/n)*(rz or r))])
    def pas(col,lay,w,*a):
        n=len(a)//2;L=[];R=[]
        for k in range(n):
            i,j=max(0,k-1),min(n-1,k+1);dx,dz=a[2*j]-a[2*i],a[2*j+1]-a[2*i+1];l=math.hypot(dx,dz) or 1;u,v=-dz/l*w*m/2,dx/l*w*m/2
            L+=[(a[2*k]+u,a[2*k+1]+v)];R+=[(a[2*k]-u,a[2*k+1]-v)]
        for k in range(n-1):p(col,lay,*L[k],*L[k+1],*R[k+1],*R[k])
    return p,kr,pas
exec(open('/tmp/claude-0/s/296628641854/scratchpad/py/malba_data.py').read())
out='const MAL='+json.dumps(MAL,separators=(',',':'))+',HR2='+json.dumps(HR2,separators=(',',':'))+',MALN='+json.dumps(NONE)+';\n'
