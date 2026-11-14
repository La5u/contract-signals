#!/bin/bash
# 2026-11-03: Z1–Z3 (cover-bid digits, out-of-region winner), plan section fixed 16:00.
cd /home/lasu/coding/contract-signals || exit 1
O=/mnt/data/contract-signals/korea-z
run() { name=$1; shift; OPENBLAS_NUM_THREADS=1 python3 -I tools/korea-cover-measures.py "$@" > $O/$name.txt 2>&1; rc=$?; echo "$name $(date -Is) exit $rc"; }
run build build --out $O/measures-z.tsv
run collusion rate --group $O/measures-z.tsv --family collusion --json $O/z-collusion.json
run court rate --group $O/measures-z.tsv --family corruption --json $O/z-court.json
run audit rate --group $O/measures-z.tsv --family corruption --court-links /home/lasu/.cache/contract-signals/korea/bai/links.jsonl --json $O/z-audit.json
echo done $(date -Is)
