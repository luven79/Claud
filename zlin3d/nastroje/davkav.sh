# davkav.sh SOUBOR JMENO "x z h …" -> JMENO_0.jpg … po 5 řádcích (vlevo ortofoto, vpravo model); město zůstává načtené, další dávka je rychlá
cd /tmp/claude-0/s/296628641854/scratchpad; pgrep -f "node srv2.js" >/dev/null || { rm -f srv_in.json; nohup node srv2.js >/dev/null 2>&1 & sleep 2; }
rm -f w_?.png w_??.png; echo '1' > jedna.js; [ "$(cat srv_kl 2>/dev/null)" = "$1$(stat -c %Y $1)$(pgrep -f 'node srv2.js')" ] || { DEV="iPhone 13 landscape" bash evz.sh $1 jedna.js t.jedna >/dev/null; echo "$1$(stat -c %Y $1)$(pgrep -f 'node srv2.js')" > srv_kl; }
python3 -I vyr.py $3 >/dev/null
set -- $1 $2 $3; F=$1; J=$2; shift 2; A="$*"; k=0
while [ $# -ge 3 ]; do V="";for q in 1 2 3 4 5 6; do [ $# -ge 3 ] || break; V="$V${V:+,}[\"w_$k\",$1,$2,0,$3,-1.5707]"; k=$((k+1)); shift 3; done; timeout 112 ./shot.sh $F "[$V]" 60 2026-06-15T10:30:00+02:00 | grep -a CHYBA; done
python3 -I - $J $A <<'P'
import sys,os
from PIL import Image,ImageDraw
A=sys.argv[2:];n=len(A)//3;W,H=946,431;a=Image.open('vyr.png').convert('RGB')
for k in range(0,n,5):
    m=min(5,n-k);o=Image.new('RGB',(2*W+6,m*(H+6)));d=ImageDraw.Draw(o)
    for r in range(m):
        i=k+r;o.paste(a.crop(((i%2)*952,(i//2)*437,(i%2)*952+W,(i//2)*437+H)),(0,r*(H+6)))
        if os.path.exists(f'w_{i}.png'):o.paste(Image.open(f'w_{i}.png').convert('RGB').resize((W,H)),(W+6,r*(H+6)))
        d.rectangle((0,r*437,150,r*437+13),fill=(0,0,0));d.text((3,r*437+1),' '.join(A[3*i:3*i+3]),fill=(255,255,0))
    o.resize((1700,int(o.height*1700/o.width))).save(f'{sys.argv[1]}_{k//5}.jpg',quality=88)
P
echo hotovo $J
