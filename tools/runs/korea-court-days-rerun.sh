#!/bin/sh
# 2026-10-28: bids and CEO hashes for the court-linked opening days (wider search, Terra settling), bid features
# rebuilt, then the court and audit ratings rerun into korea/rerun-1028/ (rerun-1026 kept for comparison).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; D=$K/bids-court-days-with-pre2010.txt; F=$K/bid-features-2026-10-28.sqlite
L=$K/bai/links.jsonl; O=$K/rerun-1028
mkdir -p $O
for stage in bids ceos; do
  for attempt in 1 2 3 4 5; do
    echo "=== $stage attempt $attempt $(date -Is)"
    python3 tools/fetch-korea-bid-results.py $stage --days $D --workers 24 --page-workers 4 --max-calls 400000 && break
    sleep 60
  done
done
python3 -I tools/match-korea-court-contracts.py --days-out $K/bids-court-days.txt > $K/prec/relink-after-days-2026-10-28.log 2>&1
echo "relink exit $? $(date -Is)"; grep opening_days_not_downloaded $K/prec/relink-after-days-2026-10-28.log
nice python3 -I tools/korea-bid-features.py --out $F > $K/bid-features-2026-10-28.log 2>&1; echo "features exit $? $(date -Is)"
run() { name=$1; shift; nice python3 -I "$@" > $O/$name.txt 2>&1; echo "$name done $(date -Is) exit $?"; }
run checks-court     tools/korea-label-checks.py --family corruption --bids $F --json $O/checks-court.json
run checks-audit     tools/korea-label-checks.py --family corruption --court-links $L --bids $F --json $O/checks-audit.json
M=PRICE-RATIO,BUYER-SHARE,SUPPLIER-DEPENDENCE,AMEND-PRICE
run ranges-court     tools/korea-curves.py --bids $F --measures $M --family corruption --json $O/ranges-court.json
run ranges-audit     tools/korea-curves.py --bids $F --measures $M --family corruption --court-links $L --json $O/ranges-audit.json
run floorgap-court   tools/korea-curves.py --bids $F --measures FLOOR-GAP --family corruption --json $O/floorgap-court.json
run floorgap-audit   tools/korea-curves.py --bids $F --measures FLOOR-GAP --family corruption --court-links $L --json $O/floorgap-audit.json
C=FLOOR-GAP,PRICE-RATIO
run counter-court    tools/korea-curves.py --bids $F --measures $C --counter $C --family corruption --json $O/counter-court.json
run counter-audit    tools/korea-curves.py --bids $F --measures $C --counter $C --family corruption --court-links $L --json $O/counter-audit.json
echo "all done $(date -Is)"
