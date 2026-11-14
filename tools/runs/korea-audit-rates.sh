#!/bin/sh
# Audit-family rates rerun (the 00:13 run ran out of memory and was stopped at 00:48), after the curves.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; B=$K/bai
while ! grep -q "audit done" $K/curves.log; do sleep 30; done
python3 -I tools/korea-label-checks.py --family corruption --court-links $B/links.jsonl --bids $K/bid-features-2026-10-24.sqlite --json $B/label-checks-full.json > $B/label-checks-full.txt 2>&1; rc=$?
echo "audit rates done $(date -Is) exit $rc"
