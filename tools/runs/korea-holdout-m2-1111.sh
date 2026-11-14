#!/bin/bash
# 2026-11-11 frozen 20 % case holdout (untested-checks-plan.md): M2 and its parts per case fold, pooled rigging + court,
# then Board of Audit labels (the family M2 never saw).
# Run: systemd-run --user --unit korea-holdout -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-holdout-m2-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/holdout
mkdir -p $O; export OPENBLAS_NUM_THREADS=1
free_gb() { df -BG --output=avail "$1" | tail -1 | tr -dc 0-9; }
for d in / /mnt/data; do [ "$(free_gb $d)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress.log; exit 1; }; done
python3 -I tools/korea-bid-controls.py --family both --bids $F --checks M2,B4,B7 --case-folds 5 --json $O/m2-both.json > $O/m2-both.txt 2>&1; echo "both exit $? $(date -Is)" >> $O/progress.log
python3 -I tools/korea-bid-controls.py --family corruption --court-links $K/bai/links.jsonl --bids $F --checks M2,B4,B7 --case-folds 5 --json $O/m2-audit.json > $O/m2-audit.txt 2>&1; echo "audit exit $? $(date -Is)" >> $O/progress.log
echo "all done $(date -Is)" >> $O/progress.log
