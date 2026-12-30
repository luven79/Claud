# hv.sh SOUBOR PREFIX : všechny pohledy cerp/hv.json -> cerp/hv/PREFIX_číslo.jpg
echo 1 > jedna.js; DEV="iPhone 13 landscape" bash evz.sh $1 jedna.js t.jedna >/dev/null
python3 -c "
import json
import os
V=[q for q in json.load(open('cerp/hv.json')) if not os.path.exists('cerp/hv/$2_'+q[0]+'.jpg')]
for k in range(0,len(V),15):print(json.dumps([['cerp/hv/$2_'+q[0]]+q[1:6] for q in V[k:k+15]]))" > cerp/hv_$2.txt
while read -r L; do TO=230 timeout 125 ./shot.sh $1 "$L" 62 2026-06-15T13:30:00+02:00 </dev/null | grep -a CHYBA; python3 - $2 <<'P'
import glob,sys
from PIL import Image
for f in glob.glob('cerp/hv/'+sys.argv[1]+'_*.png'):
    try:
        im=Image.open(f).convert('RGB');im.resize((640,round(640*im.height/im.width))).save(f[:-3]+'jpg',quality=85)
        import os;os.remove(f)
    except Exception as e:pass
P
done < cerp/hv_$2.txt
