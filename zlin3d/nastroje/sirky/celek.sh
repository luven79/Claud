# celek.sh NN : mapa povrchů a řezy po přestavbě
cd /tmp/claude-0/s/296628641854/scratchpad; bash stop2.sh; rm -rf sv/$1; bash svr.sh r55.html sv/$1 2>&1 | grep -v rw- | tail -1; bash evz.sh r55.html cst.js cst.txt >/dev/null; bash stop2.sh; python3 rez.py sv/$1 cst.txt
