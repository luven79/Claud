# narovnané pruhy podél posunutých chodníků: red starý, green nový
import sys;sys.argv=['x'];exec(open('chodp68.py').read().split("if 'zapis'")[0])
import autg_f as g;from PIL import Image,ImageDraw
W=[2052,3048,3049,4327,4438,4455,3939,4310,4499,3371,2093];K=9;A=1400;H=[h for h in NH if h[0] in W];rows=[]
for h in H:
    L=LineString(h[4]);n=int(np.ceil(L.length/(A/K)))
    for q in range(n):rows.append((h,L,q*A/K))
im=Image.new('RGB',(A,len(rows)*114));d=ImageDraw.Draw(im)
for r,(h,L,t0) in enumerate(rows):
    t=t0+np.arange(A)/K;t=t[t<L.length-.1];P=np.array([L.interpolate(v).coords[0] for v in t]);F=np.array([L.interpolate(v+.8).coords[0] for v in t])-np.array([L.interpolate(max(v-.8,0)).coords[0] for v in t]);F/=np.hypot(*F.T)[:,None];N_=np.c_[-F[:,1],F[:,0]];o=(np.arange(110)-55)/K;I=np.zeros((110,len(t),3),'u1')
    for a in range(0,len(t),180):
        p=P[a:a+180];m=(p.min(0)+p.max(0))/2;rr=max(p.max(0)-p.min(0))/2+8;px=int(rr*2*K);J=np.asarray(g.vyr(m[0],m[1],rr,px));X=p[None]+N_[None,a:a+180]*o[:,None,None];i=np.clip(((X-(m-rr))*K).astype(int),0,px-1);I[:,a:a+180]=J[i[...,1],i[...,0]]
    im.paste(Image.fromarray((255*(I/255)**.65).astype('u1')),(0,r*114))
    old=LineString(h[3])
    for a in range(0,len(t),6):
        q=P[a];e=np.array(old.interpolate(old.project(Point(q))).coords[0]);v=(e-q)@N_[a];y=r*114+55
        im.putpixel((a,y),(60,255,60));w=int(y+v*K);d.point((a,min(max(w,r*114),r*114+109)),fill=(255,60,60));d.point((a+1,min(max(w,r*114),r*114+109)),fill=(255,60,60))
    d.text((2,r*114),f'{h[0]} t{t0:.0f} {P[0].round()}',fill=(255,255,0))
im.save('chpn.png');print(im.size)
