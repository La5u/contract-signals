#!/bin/sh
# One range per continuous indicator (korea-labels-plan.md, 2026-10-25), one family at a time.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; M=PRICE-RATIO,BUYER-SHARE,SUPPLIER-DEPENDENCE,AMEND-PRICE
python3 -I tools/korea-curves.py --measures $M --json $K/ranges-collusion.json > $K/ranges-collusion.txt 2>&1; rc=$?
echo "collusion done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures $M --family corruption --json $K/ranges-court.json > $K/ranges-court.txt 2>&1; rc=$?
echo "court done $(date -Is) exit $rc"
python3 -I tools/korea-curves.py --measures $M --family corruption --court-links $K/bai/links.jsonl --json $K/ranges-audit.json > $K/ranges-audit.txt 2>&1; rc=$?
echo "audit done $(date -Is) exit $rc"
