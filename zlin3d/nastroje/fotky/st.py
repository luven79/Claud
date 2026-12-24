import sys,json
from PIL import Image,ImageDraw
P='/tmp/claude-0/s/296628641854/scratchpad/';K=[int(k) for k in sys.argv[-1].split(',')]
o=Image.new('RGB',(1900,len(K)*292))
for n,k in enumerate(K):
    im=Image.open(P+f'foto/p/{k:03d}.jpg');w,h=im.size;o.paste(im.crop((0,int(h*.38),w,int(h*.69))).resize((1900,290)),(0,n*292));ImageDraw.Draw(o).text((5,n*292+3),str(k),fill=(255,0,0))
o.save(P+'st.png')
