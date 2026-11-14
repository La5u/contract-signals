#!/bin/bash
# Same-rival pairs (korea-labels-plan.md amendment 2026-10-27): history rebuild with group_rivals, assemble, pairs, rate20.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; G=$K/group; B=$K/bai
NEW=/mnt/data/contract-signals/korea/group-history-rivals.sqlite
echo "start $(date -Is)"
while pgrep -f match-korea-court-contracts.py > /dev/null; do sleep 60; done
echo "relink done, history start $(date -Is)"
python3 -I tools/korea-group-measures.py history --workers 3 --start 2009-01-01 --end 2021-01-01 \
  --max-sqlite-bytes 9000000000 --out $NEW > $G/history-rivals.log 2>&1 || { echo "history failed $?"; exit 1; }
echo "history done $(date -Is)"
cp -a $G/measures.tsv $G/measures-before-rivals.tsv
ln -sfn $NEW $G/group-history.sqlite
python3 -I tools/korea-group-measures.py assemble > $G/assemble-rivals.log 2>&1 || { echo "assemble failed $?"; exit 1; }
echo "assemble done $(date -Is)"
cmp -s <(cut -f1-11 $G/measures.tsv) <(cut -f1-11 $G/measures-before-rivals.tsv) && echo "G1-G10 unchanged" || echo "G1-G10 CHANGED"
M=P1-COVER,P2-COMPLEMENT,P3-PLANNED-LOSERS,P4-ONE-HAND,P5-ONE-OFFICE,P6-PARTNERS
python3 -I tools/korea-group-pairs.py; echo "pairs exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --json $G/rate20-collusion.json > $G/rate20-collusion.txt 2>&1; echo "collusion exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --family corruption --json $G/rate20-court.json > $G/rate20-court.txt 2>&1; echo "court exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures-pairs.tsv --family corruption --court-links $B/links.jsonl --json $G/rate20-audit.json > $G/rate20-audit.txt 2>&1; echo "audit exit $? $(date -Is)"
echo "done $(date -Is)"
