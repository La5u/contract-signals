#!/bin/sh
# Rerun of the Korean research tables on bid-features-2026-10-25 (2021-2024 openings backfilled), one heavy job at a
# time. Outputs go to korea/rerun-1026/, so the 2026-10-24/25 results stay for comparison.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-10-25.sqlite; L=$K/bai/links.jsonl; O=$K/rerun-1026
mkdir -p $O
run() { name=$1; shift; nice python3 -I "$@" > $O/$name.txt 2>&1; echo "$name done $(date -Is) exit $?"; }
run checks-collusion tools/korea-label-checks.py --bids $F --json $O/checks-collusion.json
run checks-court     tools/korea-label-checks.py --family corruption --bids $F --json $O/checks-court.json
run checks-audit     tools/korea-label-checks.py --family corruption --court-links $L --bids $F --json $O/checks-audit.json
M=PRICE-RATIO,BUYER-SHARE,SUPPLIER-DEPENDENCE,AMEND-PRICE
run ranges-collusion tools/korea-curves.py --bids $F --measures $M --json $O/ranges-collusion.json
run ranges-court     tools/korea-curves.py --bids $F --measures $M --family corruption --json $O/ranges-court.json
run ranges-audit     tools/korea-curves.py --bids $F --measures $M --family corruption --court-links $L --json $O/ranges-audit.json
run floorgap-collusion tools/korea-curves.py --bids $F --measures FLOOR-GAP --json $O/floorgap-collusion.json
run floorgap-court     tools/korea-curves.py --bids $F --measures FLOOR-GAP --family corruption --json $O/floorgap-court.json
run floorgap-audit     tools/korea-curves.py --bids $F --measures FLOOR-GAP --family corruption --court-links $L --json $O/floorgap-audit.json
run two-ranges-audit tools/korea-curves.py --bids $F --measures PRICE-RATIO --two-ranges PRICE-RATIO --family corruption --court-links $L --json $O/two-ranges-audit.json
C=FLOOR-GAP,PRICE-RATIO
run counter-collusion tools/korea-curves.py --bids $F --measures $C --counter $C --json $O/counter-collusion.json
run counter-court     tools/korea-curves.py --bids $F --measures $C --counter $C --family corruption --json $O/counter-court.json
run counter-audit     tools/korea-curves.py --bids $F --measures $C --counter $C --family corruption --court-links $L --json $O/counter-audit.json
run index-check tools/korea-index-check.py --bids $F --json $O/index-check.json
echo "rerun all done $(date -Is)"
