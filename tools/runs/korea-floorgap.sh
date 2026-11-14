#!/bin/sh
# FLOOR-GAP one range (korea-labels-plan.md, 2026-10-25), after the range runs, one family at a time.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea
while ! grep -q "audit done" $K/ranges.log; do sleep 30; done
python3 -I tools/korea-curves.py --measures FLOOR-GAP --json $K/floorgap-collusion.json > $K/floorgap-collusion.txt 2>&1; rc=$?
echo "floorgap collusion done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures FLOOR-GAP --family corruption --json $K/floorgap-court.json > $K/floorgap-court.txt 2>&1; rc=$?
echo "floorgap court done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures FLOOR-GAP --family corruption --court-links $K/bai/links.jsonl --json $K/floorgap-audit.json > $K/floorgap-audit.txt 2>&1; rc=$?
echo "floorgap audit done $(date -Is) exit $rc"
