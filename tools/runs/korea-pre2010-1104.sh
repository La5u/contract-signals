#!/bin/bash
# 2026-11-04 (owner: "its fine if theyre old, more data is always good"): labels relinked against the 1995–2009
# contracts too; pooled refit + index check, then group targets/openings and Z1/Z2 (max and most natural) + Z3.
cd /home/lasu/coding/contract-signals || exit 1
K=/home/lasu/.cache/contract-signals/korea; O=$K/pooled-1104; Z=/mnt/data/contract-signals/korea-z-1104
F=$K/bid-features-2026-11-02.sqlite
run() { out=$1; shift; OPENBLAS_NUM_THREADS=1 python3 -I "$@" > $out 2>&1; rc=$?; echo "$(basename $out) $(date -Is) exit $rc"; }
run $O/controls2-both.txt tools/korea-bid-controls.py --family both --bids $F --clear B12 --json $O/controls2-both.json
run $O/size2-both.txt tools/korea-buyer-share-size.py --family both --bids $F --json $O/size2-both.json
run $O/index-check.txt tools/korea-index-check.py --json $O/index-check.json
run $Z/targets.txt tools/korea-group-measures.py targets --bids $F
run $Z/openings.txt tools/korea-group-measures.py openings --bids $F --workers 3
run $Z/build.txt tools/korea-cover-measures.py build --out $Z/measures-z.tsv
for fam in collusion both; do run $Z/$fam.txt tools/korea-cover-measures.py rate --group $Z/measures-z.tsv --family $fam --json $Z/z-$fam.json; done
run $Z/court.txt tools/korea-cover-measures.py rate --group $Z/measures-z.tsv --family corruption --json $Z/z-court.json
run $Z/audit.txt tools/korea-cover-measures.py rate --group $Z/measures-z.tsv --family corruption --court-links $K/bai/links.jsonl --json $Z/z-audit.json
echo done $(date -Is)
