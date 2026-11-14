#!/bin/sh
# Two ranges for audit PRICE-RATIO (korea-labels-plan.md, 2026-10-25), after the FLOOR-GAP runs.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea
while ! grep -q "floorgap audit done" $K/floorgap.log; do sleep 20; done
python3 -I tools/korea-curves.py --measures PRICE-RATIO --two-ranges PRICE-RATIO --family corruption --court-links $K/bai/links.jsonl --json $K/two-ranges-audit.json > $K/two-ranges-audit.txt 2>&1; rc=$?
echo "two ranges audit done $(date -Is) exit $rc"
