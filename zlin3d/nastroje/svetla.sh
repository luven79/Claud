# svetla.sh – stejné dva pohledy ráno, večer, v noci (telefon i počítač)
cd /tmp/claude-0/s/296628641854/scratchpad
V='[["l1",-480,300,-2.9,3,0.02],["l2",-398,285,1.9,2.2,0]]'
for D in t d; do bash stop2.sh; rm -f srv_kl srv_in.json; nohup node srv2.js >/dev/null 2>&1 & sleep 2
 if [ $D = t ]; then export DEV="iPhone 13 landscape"; else unset DEV; fi
 cd /tmp/claude-0/s/296628641854/scratchpad; echo 1 > jedna.js; bash evz.sh r55.html jedna.js t.jedna >/dev/null
 for C in 05:20 20:30 23:00; do rm -f l1.png l2.png; timeout 112 ./shot.sh r55.html "$V" 50 2026-06-15T$C:00+02:00 </dev/null; cp l1.png sl_$D${C%:*}a.png; cp l2.png sl_$D${C%:*}b.png; done; done
python3 - <<'P'
from PIL import Image
import os
o=Image.new('RGB',(2160,1000))
for r,(D,s) in enumerate([('t','a'),('t','b'),('d','a'),('d','b')]):
    for c,h in enumerate(('05','20','23')):
        f=f'sl_{D}{h}{s}.png'
        if os.path.exists(f):o.paste(Image.open(f).convert('RGB').resize((720,250)),(c*720,r*250))
o.save('svetla.jpg',quality=88)
P
bash stop2.sh; echo hotovo
