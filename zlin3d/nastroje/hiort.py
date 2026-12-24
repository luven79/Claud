# detailní ortofoto 0,125 m po dlaždicích 250 m (jen kde stojí domy): hi/{a}_{b}.jpg, x0=a*250, z0=b*250
import math,subprocess,os,sys,json
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/296628641854/scratchpad/';os.makedirs(S+'hi',exist_ok=True)
X0,Z0,X1,Z1=map(float,sys.argv[1].split(','))
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;R=6378137
mx=lambda lo:R*math.radians(lo);my=lambda la:R*math.log(math.tan(math.pi/4+math.radians(la)/2))
Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'));P=[(b[4][0][0],b[4][0][1]) for b in D['b']]+[(b[0][0]/10,b[0][1]/10) for b in json.load(open(Z+'zlin_domy.json'))['n']+json.load(open(Z+'zlin_zapad.json'))['n']]
C={}
for x,z in P:
    if X0<=x<X1 and Z0<=z<Z1:C[(int(x//250),int(z//250))]=C.get((int(x//250),int(z//250)),0)+1
T=[k for k,n in C.items() if n>=int(os.environ.get("MINN","4")) and not(os.path.exists(S+f'hi/{k[0]}_{k[1]}.jpg') and os.path.getsize(S+f'hi/{k[0]}_{k[1]}.jpg')>30000)]
print('dlaždic',len(T),flush=True)
def job(k):
    x0,z0=k[0]*250-.75,k[1]*250+.35;b=(mx(LON0+x0/KX),my(LAT0-(z0+250)/KY),mx(LON0+(x0+250)/KX),my(LAT0-z0/KY));f=S+f'hi/{k[0]}_{k[1]}.jpg'
    for _ in range(3):
        r=subprocess.run(['curl','-sL','-m','60','-o',f,'-w','%{http_code}','https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export?bbox='+','.join('%.3f'%v for v in b)+'&bboxSR=3857&imageSR=3857&size=2000,2014&format=jpg&f=image'],capture_output=True,text=True).stdout
        if r=='200' and os.path.getsize(f)>30000:return 1
    return 0
with ThreadPoolExecutor(4) as e:n=0;[None for n,r in enumerate(e.map(job,T)) if n%40==0 and print(n,flush=True) or not r and print('chyba',T[n],flush=True)]
print('hotovo')
