#!/bin/sh
# PRICE-RATIO curves (korea-labels-plan.md, amendment 2026-10-24), after the audit run (one heavy job at a time).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; B=$K/bai
while ! grep -q "audit checks done" $K/audit-relink.log; do sleep 30; done
python3 -I tools/korea-curves.py --json $K/curve-price-ratio-collusion.json > $K/curve-price-ratio-collusion.txt 2>&1; rc=$?
echo "collusion done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --family corruption --json $K/curve-price-ratio-court.json > $K/curve-price-ratio-court.txt 2>&1; rc=$?
echo "court done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --family corruption --court-links $B/links.jsonl --json $K/curve-price-ratio-audit.json > $K/curve-price-ratio-audit.txt 2>&1; rc=$?
echo "audit done $(date -Is) exit $rc"
