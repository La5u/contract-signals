#!/bin/bash
# 2026-11-11: L1–L4 rerun with the works plans complete (plan-Cnstwk 299 months). Old outputs kept as l-*-1108.*.
# Run: systemd-run --user --unit korea-l-rerun -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-l-rerun-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; O=/mnt/data/contract-signals/korea
[ "$(df --output=avail -BG /mnt/data | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free" >> $O/l-progress.log; exit 1; }
for f in $O/l-build.log $O/l-collusion.* $O/l-court.* $O/l-audit.*; do [ -e "$f" ] && mv -n "$f" "${f%.*}-1108.${f##*.}"; done
export OPENBLAS_NUM_THREADS=1
G=$K/group/measures-l.tsv
python3 -I tools/korea-e-measures.py build-l > $O/l-build.log 2>&1; echo "build exit $? $(date -Is)" >> $O/l-progress.log
python3 -I tools/korea-e-measures.py rate --only L1,L2,L3,L4 --group $G --family collusion --json $O/l-collusion.json > $O/l-collusion.log 2>&1; echo "collusion exit $? $(date -Is)" >> $O/l-progress.log
python3 -I tools/korea-e-measures.py rate --only L1,L2,L3,L4 --group $G --family corruption --json $O/l-court.json > $O/l-court.log 2>&1; echo "court exit $? $(date -Is)" >> $O/l-progress.log
python3 -I tools/korea-e-measures.py rate --only L1,L2,L3,L4 --group $G --family corruption --court-links $K/bai/links.jsonl --json $O/l-audit.json > $O/l-audit.log 2>&1; echo "audit exit $? $(date -Is)" >> $O/l-progress.log
echo "all done $(date -Is)" >> $O/l-progress.log
