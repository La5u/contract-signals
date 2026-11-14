#!/bin/sh
# Index check with the final 2026-10-26 site weights, after the site build (one heavy job at a time).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; O=$K/rerun-1026
while ! grep -q "site build done" $K/floorgap-101.log; do sleep 30; done
nice python3 -I tools/korea-index-check.py --bids $K/bid-features-2026-10-25.sqlite --json $O/index-check-final.json > $O/index-check-final.txt 2>&1
echo "index check final done $(date -Is) exit $?"
