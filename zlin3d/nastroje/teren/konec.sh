# teren5 -> ploter -> slouc -> resit -> sestavení
cd /tmp/claude-0/s/296628641854/scratchpad; bash stop2.sh >/dev/null 2>&1; python3 -I teren5.py .4|tail -1; python3 -I ploter.py|tail -1; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -I slouc.py; LADIT=1 NMAX=${NM:-38000} python3 -I resit.py > resn.log 2>&1; grep -E "rror|řeky|kolo 2|jemných" resn.log; bash bld55.sh | tail -1
