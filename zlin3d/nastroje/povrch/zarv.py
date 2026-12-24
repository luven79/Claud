import sys,numpy as np
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';a=np.array(Image.open(S+'zm_povrch0.png').convert('RGB'));b=np.array(Image.open(S+'zm_povrch1.png').convert('RGB'))
q=list(map(float,sys.argv[1:]));h=60;sys.path.insert(0,S)
o=Image.new('RGB',(4*484,len(q)//2*404))
for n in range(0,len(q),2):
    x,z=q[n],q[n+1];i,j=int((x+3500)//1250),int((z+6800)//1250);im=Image.open(S+f'ort/{i}_{j}.jpg').convert('RGB');X=(x+3500-i*1250)*2;Z=(z+6800-j*1250)*2
    o.paste(im.crop((X-120,Z-100,X+120,Z+100)).resize((480,400)),(0,n//2*404))
    c=np.asarray(im.crop((X-120,Z-100,X+120,Z+100))).astype('f4');from scipy import ndimage as nd;c=nd.uniform_filter(c,(3,3,1));r,g,b2=c[...,0],c[...,1],c[...,2];s=r+g+b2;e=(2*g-r-b2)/(s+12);dk=s<170;gr=np.where(dk,(g>b2)&(e>0),e>.024);v=np.where(gr[...,None],np.where(dk[...,None],[0,120,0],[0,230,0]),np.where(dk[...,None],[60,60,120],[190,190,190])).astype(np.uint8);o.paste(Image.fromarray(v).resize((480,400),0),(3*484,n//2*404))
    for k,m in enumerate((a,b)):
        X2=(x+3500)/2;Z2=(z+6800)/2;o.paste(Image.fromarray(m).crop((X2-30,Z2-25,X2+30,Z2+25)).resize((480,400),0),((k+1)*484,n//2*404))
o.save(S+'z1.png')
