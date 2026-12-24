# dvoj.sh SOUBOR "x z h x z h x z h" -> xx.png : vlevo ortofoto, vpravo model (po řádcích)
F=$1; set -- $2; V="";N="";k=0
A="$*"
while [ $# -ge 3 ]; do k=$((k+1)); V="$V${V:+,}[\"v$k\",$1,$2,0,$3,-1.5707]"; N="$N v$k"; shift 3; done
python3 -I vyr.py $A >/dev/null; rm -f v?.png; bash sv.sh $F "[$V]" 60 $N 2>/dev/null | grep -v KONEC | grep CHYBA
python3 -I - $k <<'P'
import sys
from PIL import Image
n=int(sys.argv[1]);a=Image.open('vyr.png').convert('RGB');W,H=946,431
o=Image.new('RGB',(2*W+6,n*(H+6)))
for i in range(n):
    o.paste(a.crop(((i%2)*952,(i//2)*437,(i%2)*952+W,(i//2)*437+H)),(0,i*(H+6)));o.paste(Image.open(f'v{i+1}.png').convert('RGB').resize((W,H)),(W+6,i*(H+6)))
o.save('xx.png')
P
