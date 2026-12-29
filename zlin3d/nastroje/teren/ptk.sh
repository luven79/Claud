# ptk.sh – čerstvé načtení a příčný sklon + trhliny
cd /tmp/claude-0/s/296628641854/scratchpad; rm -f ptk.done; bash stop2.sh >/dev/null 2>&1
for s in ${1:-pric trh}; do bash evz.sh r55.html $s.js ${s}_69.txt >/dev/null 2>&1; done; bash stop2.sh >/dev/null 2>&1; echo ok > ptk.done
