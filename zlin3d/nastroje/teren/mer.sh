# změří hotový model: vlny, příčný sklon, terén u domů
F=$1; X=$2; shift 2
for t in "$@"; do bash evz.sh $F $t.js ${t}_$X.txt >/dev/null; done
