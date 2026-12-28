"""signál čar podél T. Bati: kontrast čáry proti asfaltu po 0,25 m, vykreslený jako pruhy"""
from tb1 import *
import cv2
M.init();ds=.2;S=np.arange(490,2158,ds);oo=np.arange(-8,8,.1);SS,OO=np.meshgrid(S,oo);x,z=bod(S[None]*1.,0*S[None]);
x,z=bod(SS,OO);im=np.nan_to_num(M.smp(x,z)).astype('f4').mean(2)
# místní kontrast: střed − okolí ±0.6 m, dělený jasem okolí
bg=cv2.blur(im,(1,3));lo=(np.roll(bg,7,0)+np.roll(bg,-7,0))/2;C=(im-lo)/np.maximum(lo,25);np.savez('tb2.npz',C=C,S=S,oo=oo,im=im)
# mapa: 330 m na řádek, svisle −7..7,5
o=Image.new('L',(1660,5*310));d=ImageDraw.Draw(o)
for j in range(5):
    a=j*1660;c=C[:,a:a+1660];o.paste(Image.fromarray(np.clip(c*260+60,0,255).astype('u1')).resize((c.shape[1],300)),(0,j*310))
    for t in range(0,332,10):d.line((t*5,j*310,t*5,j*310+6),fill=255);d.text((t*5+2,j*310),str(490+j*332+t) if t%20==0 else '',fill=255)
    for q in range(-6,8,2):d.text((0,j*310+(q+8)*300/16-5),str(q),fill=255)
o.save('tb2.png')
