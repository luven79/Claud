# ocima.sh SOUBOR JMENO '[["n",x,z,yaw,v,pitch],…]' -> JMENO.jpg (mřížka po 2); město zůstává načtené
cd /tmp/claude-0/s/296628641854/scratchpad; pgrep -f "node srv2.js" >/dev/null || { rm -f srv_in.json; nohup node srv2.js >/dev/null 2>&1 & sleep 2; }
echo 1 > jedna.js; [ "$(cat srv_kl 2>/dev/null)" = "$1$(stat -c %Y $1)$(pgrep -f 'node srv2.js')" ] || { DEV="iPhone 13 landscape" bash evz.sh $1 jedna.js t.jedna >/dev/null; echo "$1$(stat -c %Y $1)$(pgrep -f 'node srv2.js')" > srv_kl; }
python3 -c "
import json,sys
v=json.loads(sys.argv[1])
for k in range(0,len(v),6):print(json.dumps(v[k:k+6]))" "$3" > oc_v.txt
while read -r L; do timeout 112 ./shot.sh $1 "$L" 65 2026-06-15T10:30:00+02:00 </dev/null | grep -a CHYBA; done < oc_v.txt
python3 -I - "$2" "$3" <<'P'
import sys,json,os
from PIL import Image,ImageDraw
v=json.loads(sys.argv[2]);W,H=900,410;o=Image.new('RGB',(2*W,(len(v)+1)//2*H));d=ImageDraw.Draw(o)
for i,q in enumerate(v):
    if os.path.exists(q[0]+'.png'):o.paste(Image.open(q[0]+'.png').convert('RGB').resize((W,H)),(i%2*W,i//2*H))
    d.rectangle((i%2*W,i//2*H,i%2*W+130,i//2*H+12),fill=0);d.text((i%2*W+2,i//2*H),f'{i} {q[1]:.0f},{q[2]:.0f}',fill=(255,255,0))
o.save(sys.argv[1]+'.jpg',quality=88)
P
echo hotovo $2
