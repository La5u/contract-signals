#!/bin/bash
# 2026-11-11 remaining inputs for the empirical-Bayes site points on rigging + court + Board of Audit labels:
# concentration checks (G3, G4, N4) at equal value with rigged prices deflated x1.3, and B12's clear side.
# Run: systemd-run --user --unit korea-eb-site -p MemoryMax=9G -p MemorySwapMax=9G bash /home/lasu/coding/contract-signals/tools/runs/korea-eb-site-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/eb
L=$O/court-plus-audit-links.jsonl; export OPENBLAS_NUM_THREADS=1
for d in / /mnt/data; do [ "$(df -BG --output=avail $d | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress-site.log; exit 1; }; done
python3 -I tools/korea-buyer-share-size.py --family both --court-links $L --checks G3,G4,N4 --json $O/size-audit.json > $O/size-audit.txt 2>&1; echo "size exit $? $(date -Is)" >> $O/progress-site.log
python3 -I tools/korea-bid-controls.py --family both --court-links $L --bids $F --checks B12 --clear B12 --models 'competition state (BC2 x B5) x value x type x period' --json $O/b12-clear-audit.json > $O/b12-clear-audit.txt 2>&1; echo "b12 exit $? $(date -Is)" >> $O/progress-site.log
echo "all done $(date -Is)" >> $O/progress-site.log
