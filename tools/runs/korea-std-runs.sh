#!/bin/sh
# Standard bid indicators on the collusion and court families, after the audit run (one heavy job at a time).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea
while ! grep -q "audit checks done" $K/rerun-seq.log; do sleep 30; done
python3 -I tools/korea-label-checks.py --bids $K/bid-features-2026-10-24.sqlite --json $K/label-checks-std-collusion.json > $K/label-checks-std-collusion.txt 2>&1
echo "collusion done $(date -Is)"
python3 -I tools/korea-label-checks.py --family corruption --bids $K/bid-features-2026-10-24.sqlite --json $K/label-checks-std-court.json > $K/label-checks-std-court.txt 2>&1
echo "court done $(date -Is)"
