#!/bin/bash
# 2026-11-03: one index fitted on rigging + court labels together (owner: "test it"), same rules as prep-1102.
cd /home/lasu/coding/contract-signals || exit 1
O=/home/lasu/.cache/contract-signals/korea/pooled-1103; F=/home/lasu/.cache/contract-signals/korea/bid-features-2026-11-02.sqlite
run() { name=$1; shift; OPENBLAS_NUM_THREADS=1 python3 -I "$@" > $O/$name.txt 2>&1; echo "$name $(date -Is) exit $?"; }
run controls2-both tools/korea-bid-controls.py --family both --bids $F --clear B12 --json $O/controls2-both.json
run size2-both tools/korea-buyer-share-size.py --family both --bids $F --json $O/size2-both.json
echo done $(date -Is)
