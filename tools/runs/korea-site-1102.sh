#!/bin/bash
# 2026-11-02, after korea-prep-1102.sh and its cuts checked: site letters (BC2, BV1, B8, C11 appended) and the Korean
# site build into ~/.cache/contract-signals/korea/site. Upload to Cloudflare stays the owner's step.
# Run: systemd-run --user --scope -p MemoryMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-site-1102.sh > ~/.cache/contract-signals/korea/site-1102.log 2>&1
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=$K/prep-1102
mkdir -p $O
python3 -I tools/korea-site-checks.py --bids $F --workers 4 --out $K/site-checks-2026-11-02.tsv > $O/site-checks.txt 2>&1; rc=$?; echo "site-checks $(date -Is) exit $rc"
[ -s $K/site-checks-2026-11-02.tsv ] || exit 1
[ "$1" = --build ] || exit 0  # the build needs the final points in checks-national.js (top.json)
python3 tools/build-korea-site.py --bids $F --checks $K/site-checks-2026-11-02.tsv > $O/site-build.txt 2>&1; rc=$?; echo "site-build $(date -Is) exit $rc"
