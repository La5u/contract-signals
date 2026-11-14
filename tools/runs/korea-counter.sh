#!/bin/sh
# Counter-ranges (korea-labels-plan.md, 2026-10-25) for FLOOR-GAP and PRICE-RATIO, after the two-range run.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; M=FLOOR-GAP,PRICE-RATIO
while ! grep -q "two ranges audit done" $K/two-ranges.log; do sleep 20; done
python3 -I tools/korea-curves.py --measures $M --counter $M --json $K/counter-collusion.json > $K/counter-collusion.txt 2>&1; rc=$?
echo "counter collusion done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures $M --counter $M --family corruption --json $K/counter-court.json > $K/counter-court.txt 2>&1; rc=$?
echo "counter court done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures $M --counter $M --family corruption --court-links $K/bai/links.jsonl --json $K/counter-audit.json > $K/counter-audit.txt 2>&1; rc=$?
echo "counter audit done $(date -Is) exit $rc"
