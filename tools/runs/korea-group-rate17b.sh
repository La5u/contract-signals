#!/bin/sh
# G1-G7 ratings (korea-labels-plan.md, group indicators 2026-10-26); G9/G10 inputs still downloading, so not rated here.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; G=$K/group; B=$K/bai
M=G1-CO-BID,G2-ROTATION,G3-COVER,G4-TURF,G5-STABLE-GAP,G6-FUTILE,G7-PICK-MATCH
python3 -I tools/korea-group-measures.py true; echo "assemble skipped $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --json $G/rate17b-collusion.json > $G/rate17b-collusion.txt 2>&1; echo "collusion exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --family corruption --json $G/rate17b-court.json > $G/rate17b-court.txt 2>&1; echo "court exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --family corruption --court-links $B/links.jsonl --json $G/rate17b-audit.json > $G/rate17b-audit.txt 2>&1; echo "audit exit $? $(date -Is)"
