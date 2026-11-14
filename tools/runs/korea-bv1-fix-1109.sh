#!/bin/bash
# 2026-11-09: BV1 reruns after treating 0 valid bids as unknown (a gap in the opening data), both labels and both
# resampling modes; "before" = /mnt/data/contract-signals/korea/case-trial/checks-*.
# Run: systemd-run --user --unit korea-bv1-fix -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-bv1-fix-1109.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite
O=/mnt/data/contract-signals/korea/bv1-fix; mkdir -p $O
[ "$(df --output=avail -BG /mnt/data | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free" >> $O/progress.log; exit 1; }
for mode in case buyer; do
  if [ $mode = buyer ]; then unset CASE_RESAMPLE; else export CASE_RESAMPLE=1; fi
  for fam in collusion corruption; do
    python3 -I tools/korea-label-checks.py --family $fam --bids $F --json $O/checks-$fam-$mode.json > $O/checks-$fam-$mode.txt 2>&1; rc=$?
    echo "$fam $mode $(date -Is) exit $rc" >> $O/progress.log
  done
done
echo "all done $(date -Is)" >> $O/progress.log
