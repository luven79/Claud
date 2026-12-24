import numpy as np,math,sys
NS={};exec(open('chst0.py').read(),NS);dsm=NS['dsm'];gr=NS['gr']
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
def test(a,b):
    im=np.asarray(Image.open(f'hi/{a}_{b}.jpg').convert('L').resize((250,250),Image.BOX)).astype(float)
    X,Y=np.meshgrid(np.arange(250)+a*250+.5,np.arange(250)+b*250+.5);h=dsm(X,Y);g=gr(X,Y)
    if np.isnan(h).any():return None
    low=(h-g<.6)   # jen zem, ta není na snímku posunutá
    best=[]
    for az in range(80,200,10):
        for el in range(25,66,5):
            sx,sz=math.sin(math.radians(az)),-math.cos(math.radians(az));t=math.tan(math.radians(el));s=np.zeros(h.shape,bool)
            for d in range(2,45,2):s|=dsm(X+sx*d,Y+sz*d)>h+d*t+.4
            m=s&low;n=~s&low
            if m.sum()<500 or n.sum()<500:continue
            best.append((np.corrcoef(s[low],im[low])[0,1],az,el))
    best.sort();return best[:2]
for a,b in[(-1,-1),(0,0),(-6,1),(4,-8),(-8,-8),(10,2),(0,-24),(5,-26),(-13,5),(12,-3)]:
    try:print(a,b,test(a,b))
    except Exception as e:print(a,b,e)
