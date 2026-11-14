#!/bin/bash
# 2026-11-11 empirical-Bayes rating on the site's controlled bases: every check under value x type x period and under
# competition state x value x type x period, (a) today's index labels (rigging + court), (b) the same plus Board of
# Audit findings. Then tools/korea-eb-rating.py --controls on each JSON.
# Run: systemd-run --user --unit korea-eb-controls -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-eb-controls-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/eb
export OPENBLAS_NUM_THREADS=1
for d in / /mnt/data; do [ "$(df -BG --output=avail $d | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress-controls.log; exit 1; }; done
M='value x type x period|competition state (BC2 x B5) x value x type x period'
C='A1,A1b,A1c,A2,A3,A4,A5,A6,B1,B10,B11,B12,B2,B3,B4,B5,B6,B7,B8,B9,BID-COUNT,BID-VALID,F1,F2,G2,G3,G4,G5,G6,K1,K2,K3,K4,K5,K6,K7,M1,M2,N1,N2,N4,N5,N6,N7,U2,UA-C1,UA-C11,UA-C12,UA-C13,UA-C14,UA-C15,UA-C2,UA-C9,UA-D2,UA-K5'
python3 -I tools/korea-bid-controls.py --family both --bids $F --checks "$C" --models "$M" --json $O/controls-both.json > $O/controls-both.txt 2>&1; echo "both exit $? $(date -Is)" >> $O/progress-controls.log
python3 -I tools/korea-bid-controls.py --family both --court-links $O/court-plus-audit-links.jsonl --bids $F --checks "$C" --models "$M" --json $O/controls-audit.json > $O/controls-audit.txt 2>&1; echo "audit exit $? $(date -Is)" >> $O/progress-controls.log
echo "all done $(date -Is)" >> $O/progress-controls.log
