"""Výškopis z AWS Terrain Tiles (terrarium, z14) -> mřížka v lokálních metrech (zlin_dem.png)."""
import numpy as np, math, sys, json
from PIL import Image
TILES=sys.argv[1]; OUT=sys.argv[2]
Z=14; X0,X1,Y0,Y1=8993,8998,5606,5612  # od 5606 včetně Rackové na severu
LAT0,LON0=49.2263,17.6670
KX=111320*math.cos(math.radians(LAT0)); KY=110540
mos=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256))
for x in range(X0,X1+1):
    for y in range(Y0,Y1+1):
        a=np.asarray(Image.open(f'{TILES}/t_{x}_{y}.png').convert('RGB')).astype(float)
        mos[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
# mřížka v metrech
S=10; GX0,GX1,GZ0,GZ1=-3500,4000,-6800,3200
xs=np.arange(GX0,GX1+1,S); zs=np.arange(GZ0,GZ1+1,S)
XX,ZZ=np.meshgrid(xs,zs)
lon=LON0+XX/KX; lat=LAT0-ZZ/KY; n=2**Z
px=((lon+180)/360*n-X0)*256-0.5
py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-Y0)*256-0.5
x0=np.floor(px).astype(int); y0=np.floor(py).astype(int); fx=px-x0; fy=py-y0
g=lambda yy,xx: mos[np.clip(yy,0,mos.shape[0]-1),np.clip(xx,0,mos.shape[1]-1)]
H=(g(y0,x0)*(1-fx)*(1-fy)+g(y0,x0+1)*fx*(1-fy)+g(y0+1,x0)*(1-fx)*fy+g(y0+1,x0+1)*fx*fy)
# vyhlazení (gauss sigma ~2 buňky) – potlačí šum a "schody" ze zdroje
def blur(a,s=2.0):
    r=int(3*s); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum()
    a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),0,a)
    return np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),1,a)
H=blur(H)
base=float(H[(0-GZ0)//S,(0-GX0)//S])
q=np.round((H-base)*10).astype('<i2')  # decimetry relativně k náměstí Míru
# PNG: R = horní bajt, G = dolní bajt hodnoty (decimetry + 32768)
u=(q.astype(np.int32)+32768).astype(np.uint32)
rgb=np.stack([(u>>8)&255,u&255,np.zeros_like(u)],-1).astype(np.uint8)
Image.fromarray(rgb,'RGB').save(OUT,optimize=True)
meta=dict(x0=GX0,z0=GZ0,step=S,nx=len(xs),nz=len(zs),base=round(base,1))
print(meta,'min',H.min().round(1),'max',H.max().round(1))
