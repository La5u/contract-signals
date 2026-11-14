#!/bin/bash
# 2026-11-10 early termination UA-C14 (plan section of that date): pooled rigging + court controls, then audit raw rates.
# Run: systemd-run --user --unit korea-c14 -p MemoryMax=5G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-c14-1110.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite
O=/mnt/data/contract-signals/korea/c14; mkdir -p $O
[ "$(df --output=avail -BG /mnt/data | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free" >> $O/progress.log; exit 1; }
export OPENBLAS_NUM_THREADS=1
python3 -I tools/korea-bid-controls.py --family both --bids $F --checks UA-C14,UA-C13 --json $O/c14-both.json > $O/c14-both.txt 2>&1; echo "controls exit $? $(date -Is)" >> $O/progress.log
python3 -I tools/korea-label-checks.py --family corruption --court-links $K/bai/links.jsonl --bids $F --json $O/c14-audit.json > $O/c14-audit.txt 2>&1; echo "audit exit $? $(date -Is)" >> $O/progress.log
echo "all done $(date -Is)" >> $O/progress.log
