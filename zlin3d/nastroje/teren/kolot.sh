timeout 900 bash vse.sh > vse.log 2>&1; grep "kolo 2\|vybr\|rror" vse.log
bash evz.sh r55.html auts.js auts2.txt >/dev/null; bash stop2.sh; python3 autsp.py auts2.txt 2>/dev/null| sed -n 2,3p; python3 autk.py; echo KONEC
