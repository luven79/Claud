# vloží do sestaveného modelu měření všech dveří a vrat (výška prahu nad zemí 0,6 m a 2,5 m před nimi) a zapíše r55t.html;
# pak: evz.sh r55t.html s výrazem JSON.stringify({s:self.__sd||[],d:self.__dv||[]})
s=open('r55.html').read()
a="  const wallQ=(o,i,ax,az,bx,bz,y0,y1,col,u0,u1,v0,v1)=>{"
assert s.count(a)==1
s=s.replace(a,a+"if(/door/.test(o.k)){const L0=Math.hypot(bx-ax,bz-az),n1=-(bz-az)/L0,n2=(bx-ax)/L0,X=(ax+bx)/2,Z=(az+bz)/2;(self.__dv||(self.__dv=[])).push([i,o.k,+X.toFixed(1),+Z.toFixed(1),+y0.toFixed(2),+H(X+n1*.6,Z+n2*.6).toFixed(2),+H(X+n1*2.5,Z+n2*2.5).toFixed(2),+n1.toFixed(2),+n2.toFixed(2),blds[i]&&blds[i].st])}")
open('r55t.html','w').write(s)
