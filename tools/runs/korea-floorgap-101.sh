#!/bin/sh
# FLOOR-GAP cut 0.97 -> 1.01 (2026-10-26): rate table and index check at the site's cut, then site checks on
# bid-features-2026-10-25 and a Korean site build into site-2026-10-26/ (the live build in site/ stays until upload).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-10-25.sqlite; O=$K/rerun-1026
run() { name=$1; shift; nice python3 -I "$@" > $O/$name.txt 2>&1; echo "$name done $(date -Is) exit $?"; }
run checks-collusion-101 tools/korea-label-checks.py --bids $F --json $O/checks-collusion-101.json
run index-check-101 tools/korea-index-check.py --bids $F --json $O/index-check-101.json
nice python3 -I tools/korea-site-checks.py --bids $F --workers 4 > $K/site-checks-2026-10-26.log 2>&1; echo "site checks done $(date -Is) exit $?"
nice python3 -I tools/build-korea-site.py --out $K/site-2026-10-26 > $K/build-site-2026-10-26.log 2>&1; echo "site build done $(date -Is) exit $?"
