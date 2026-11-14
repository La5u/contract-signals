#!/bin/sh
# G9/G10 ratings after the G9 (firms) and G10 (joint) downloads finished.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; G=$K/group; B=$K/bai
M=G9-SHARED-CONTACT,G10-CONSORTIUM
python3 -I tools/korea-group-measures.py assemble; echo "assemble exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --json $G/rate18-collusion.json > $G/rate18-collusion.txt 2>&1; echo "collusion exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --family corruption --json $G/rate18-court.json > $G/rate18-court.txt 2>&1; echo "court exit $? $(date -Is)"
python3 -I tools/korea-curves.py --measures $M --group $G/measures.tsv --family corruption --court-links $B/links.jsonl --json $G/rate18-audit.json > $G/rate18-audit.txt 2>&1; echo "audit exit $? $(date -Is)"
