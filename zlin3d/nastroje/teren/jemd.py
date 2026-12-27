# jemný výškopis kolem bodu přímo ze serveru: python3 jemd.py x z r krok vrstva
import sys,math,io,urllib.request,numpy as np
from PIL import Image
LAT0,LON0=49.2263,17.6670;kx=111320*math.cos(math.radians(LAT0));kz=111132
def get(x,z,r,st,lay):
    x-=.75;z+=.35;n=int(2*r/st);b=(LON0+(x-r)/kx,LAT0-(z+r)/kz,LON0+(x+r)/kx,LAT0-(z-r)/kz)
    u=f"https://ags.cuzk.gov.cz/arcgis2/rest/services/{lay}/ImageServer/exportImage?bbox={','.join(f'{v:.8f}' for v in b)}&bboxSR=4326&imageSR=4326&size={n},{n}&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image"
    return np.array(Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=40).read())))-224.4413
if __name__=='__main__':
    for lay in('dmr5g','dmp1g','dmp'):
        for nm,(x,z) in dict(J=(-385,37),S=(-374,-25)).items():
            A=get(x,z,22,1,lay);np.save(f'jd_{nm}_{lay}.npy',A);print(nm,lay,A.shape,A.min().round(1),A.max().round(1))
