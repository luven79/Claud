# okolí modelu: terén DMR 5G po 60 m a ortofoto; čtverec x -24000..24000, z -24000..24000 (dílky)
import math,subprocess,os
from concurrent.futures import ThreadPoolExecutor
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540
R=24000;S=8000
def job(a):
    k,i,j=a;x0=-R+i*S;z0=-R+j*S;b=(LON0+x0/KX,LAT0-(z0+S)/KY,LON0+(x0+S)/KX,LAT0-z0/KY)
    if k=='d':
        f=f'okoli/d_{i}_{j}.tif';u='https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer/exportImage?bbox='+','.join('%.8f'%v for v in b)+'&bboxSR=4326&imageSR=4326&size=400,400&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image'
    else:
        M=lambda lo,la:(lo*20037508.342789244/180,math.log(math.tan(math.pi/4+math.radians(la)/2))*6378137.)
        p,q=M(b[0],b[1]),M(b[2],b[3])
        f=f'okoli/o_{i}_{j}.jpg';u=f'https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export?bbox={p[0]:.2f},{p[1]:.2f},{q[0]:.2f},{q[1]:.2f}&bboxSR=3857&imageSR=3857&size=1000,1000&format=jpg&f=image'
    if os.path.exists(f) and os.path.getsize(f)>20000:return a,'mam'
    r=subprocess.run(['curl','-sL','-m','90','-o',f,'-w','%{http_code} %{size_download} %{content_type}',u],capture_output=True,text=True);return a,r.stdout
with ThreadPoolExecutor(3) as e:
    for r in e.map(job,[(k,i,j) for k in 'do' for j in range(6) for i in range(6)]):print(*r,flush=True)
