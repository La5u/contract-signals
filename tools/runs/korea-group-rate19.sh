#!/bin/sh
# Pairs P1-P6 (plan "Pairs, fixed 2026-10-27").
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; G=$K/group; B=$K/bai
M=P1-COVER,P2-COMPLEMENT,P3-PLANNED-LOSERS,P4-ONE-HAND,P5-ONE-OFFICE,P6-PARTNERS
python3 -I tools/korea-group-pairs.py; echo "pairs exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --json $G/rate19-collusion.json > $G/rate19-collusion.txt 2>&1; echo "collusion exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --family corruption --json $G/rate19-court.json > $G/rate19-court.txt 2>&1; echo "court exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --family corruption --court-links $B/links.jsonl --json $G/rate19-audit.json > $G/rate19-audit.txt 2>&1; echo "audit exit $? $(date -Is)"
