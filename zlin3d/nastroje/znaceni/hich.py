# detailní ortofoto 0,125 m po dlaždicích 250 m (jen kde stojí domy): hi/{a}_{b}.jpg, x0=a*250, z0=b*250
import math,subprocess,os,sys,json
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/296628641854/scratchpad/';os.makedirs(S+'hi',exist_ok=True)
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;R=6378137
mx=lambda lo:R*math.radians(lo);my=lambda la:R*math.log(math.tan(math.pi/4+math.radians(la)/2))
T=[tuple(t) for t in json.load(open(S+'hi_chybi.json')) if not os.path.exists(S+f'hi/{t[0]}_{t[1]}.jpg')]
print('dlaždic',len(T),flush=True)
def job(k):
    x0,z0=k[0]*250-.75,k[1]*250+.35;b=(mx(LON0+x0/KX),my(LAT0-(z0+250)/KY),mx(LON0+(x0+250)/KX),my(LAT0-z0/KY));f=S+f'hi/{k[0]}_{k[1]}.jpg'
    for _ in range(3):
        r=subprocess.run(['curl','-sL','-m','60','-o',f,'-w','%{http_code}','https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export?bbox='+','.join('%.3f'%v for v in b)+'&bboxSR=3857&imageSR=3857&size=2000,2014&format=jpg&f=image'],capture_output=True,text=True).stdout
        if r=='200' and os.path.getsize(f)>30000:return 1
    return 0
with ThreadPoolExecutor(4) as e:n=0;[None for n,r in enumerate(e.map(job,T)) if n%40==0 and print(n,flush=True) or not r and print('chyba',T[n],flush=True)]
print('hotovo')
