#!/bin/bash
# 2026-11-09: the pooled labels (rigging + court) the site's points come from, buyer vs case resampling; see korea-case-resample-1108.sh.
# Run: systemd-run --user --unit korea-case-pooled -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-case-resample-pooled-1109.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/case-trial
run() { name=$1; shift; [ -s $O/$name.json ] && return; room; OPENBLAS_NUM_THREADS=1 python3 -I "$@" > $O/$name.txt 2>&1; rc=$?; echo "$name $(date -Is) exit $rc" >> $O/progress-pooled.log; }
# Other projects may be using the memory: start each step only with room for it (a system-wide OOM at 03:03 killed one).
room() { until [ $(awk '/MemAvailable/{a=$2}/SwapFree/{s=$2}END{print ((a+s)>12000000 && a>3000000)?1:0}' /proc/meminfo) = 1 ]; do sleep 120; done; }
for mode in case buyer; do
  if [ $mode = buyer ]; then unset CASE_RESAMPLE; else export CASE_RESAMPLE=1; fi
  run size-both-$mode tools/korea-buyer-share-size.py --family both --bids $F --checks G3,G4,N4 --json $O/size-both-$mode.json
  run controls-both-$mode tools/korea-bid-controls.py --family both --bids $F --clear B12 --json $O/controls-both-$mode.json
done
echo "all done $(date -Is)" >> $O/progress-pooled.log
