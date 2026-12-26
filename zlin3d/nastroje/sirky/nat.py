# natočený výřez ortofota v osách podchodu: s0 s1 o0 o1 k soubor
from PIL import Image,ImageDraw,ImageEnhance
import numpy as np,cv2,sys
s0,s1,o0,o1,k=map(int,sys.argv[1:6])
im=np.array(Image.open('hi/-3_-2.jpg').convert('RGB').resize((2000,2000)))
S,O=np.meshgrid(np.arange(s0,s1,1/k),np.arange(o0,o1,1/k))
X=-558+.845*S-.535*O;Z=-326.5+.535*S+.845*O
q=cv2.remap(im,((X+750)*8-.5).astype('f4'),((Z+500)*8-.5).astype('f4'),cv2.INTER_CUBIC)
q=ImageEnhance.Contrast(ImageEnhance.Brightness(Image.fromarray(q)).enhance(1.3)).enhance(1.2);d=ImageDraw.Draw(q)
for s in range(s0,s1):d.line(((s-s0)*k,0,(s-s0)*k,8),fill='red');d.text(((s-s0)*k+2,8),str(s),fill='red')
for o in range(o0,o1):d.line((0,(o-o0)*k,8,(o-o0)*k),fill='red');d.text((10,(o-o0)*k-5),str(o),fill='red')
q.save(sys.argv[6])
