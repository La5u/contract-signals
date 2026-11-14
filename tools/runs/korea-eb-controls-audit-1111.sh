#!/bin/bash
# 2026-11-11 audit-pooled half of korea-eb-controls-1111.sh, rerun alone (it was OOM-killed at 6G).
# Run: systemd-run --user --unit korea-eb-controls-audit -p MemoryMax=9G -p MemorySwapMax=9G bash /home/lasu/coding/contract-signals/tools/runs/korea-eb-controls-audit-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/eb
export OPENBLAS_NUM_THREADS=1
for d in / /mnt/data; do [ "$(df -BG --output=avail $d | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress-controls.log; exit 1; }; done
eval "$(grep -E '^(M|C)=' tools/runs/korea-eb-controls-1111.sh)"
python3 -I tools/korea-bid-controls.py --family both --court-links $O/court-plus-audit-links.jsonl --bids $F --checks "$C" --models "$M" --json $O/controls-audit.json > $O/controls-audit.txt 2>&1; echo "audit exit $? $(date -Is)" >> $O/progress-controls.log
python3 -I tools/korea-eb-rating.py --controls $O/controls-audit.json --json $O/eb-controls-audit.json > $O/eb-controls-audit.txt 2>&1; echo "eb audit exit $? $(date -Is)" >> $O/progress-controls.log
