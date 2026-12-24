cd /tmp/claude-0/s/296628641854/scratchpad
while pgrep -f hich.py >/dev/null; do sleep 3; done
python3 -I - <<'P' > znac_dl.txt
import json,math,os
S='/tmp/claude-0/s/296628641854/scratchpad/';T={}
for r in json.load(open(S+'cesty.json')):
    if r[0] not in('primary','secondary','tertiary','residential','unclassified','motorway','service') or r[1]<3:continue
    l=r[3]
    for i in range(0,len(l)-3,2):
        L=math.hypot(l[i+2]-l[i],l[i+3]-l[i+1]);n=max(1,int(L/10))
        for k in range(n+1):T[math.floor((l[i]+(l[i+2]-l[i])*k/n)/250),math.floor((l[i+1]+(l[i+3]-l[i+1])*k/n)/250)]=1
print(*[f'{a}_{b}' for a,b in sorted(T) if os.path.exists(S+f'hi/{a}_{b}.jpg')],sep='\n')
P
rm -rf znac; export OMP_NUM_THREADS=1 OPENCV_NUM_THREADS=1
split -n r/3 -d znac_dl.txt zncast; for f in zncast0?; do python3 -I znac.py $(cat $f) > $f.log 2>&1 & done; wait; echo hotovo > znac/HOTOVO
