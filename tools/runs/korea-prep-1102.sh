#!/bin/bash
# 2026-11-02 Korean fixes, prepared, started only on the owner's word. One heavy job at a time.
# Run: systemd-run --user --scope -p MemoryMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-prep-1102.sh > ~/.cache/contract-signals/korea/prep-1102.log 2>&1
# 1. label checks, both families (G5/G6/UA-C11 now signal before the two-year window closes)
# 2. bid controls, both families (price-slot model for UA-C9 vs K7; controlled points for the bid checks)
# 3. size controls, both families (G3, N4)
# 4. ranges and counter-ranges on the lot-split bids (FLOOR-GAP cut and its negative points, PRICE-RATIO range)
# Then korea-site-1102.sh (site letters and build) once the cuts in 4 are checked: a moved FLOOR-GAP cut or K7 range
# changes the letters.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=$K/prep-1102
mkdir -p $O
[ -f $F ] || { echo "missing $F"; exit 1; }
run() { name=$1; shift; python3 -I "$@" > $O/$name.txt 2>&1; rc=$?; echo "$name $(date -Is) exit $rc"; }
run checks-collusion  tools/korea-label-checks.py --bids $F --json $O/checks-collusion.json
run checks-corruption tools/korea-label-checks.py --family corruption --bids $F --json $O/checks-corruption.json
run controls-collusion  tools/korea-bid-controls.py --bids $F --json $O/controls-collusion.json
run controls-corruption tools/korea-bid-controls.py --family corruption --bids $F --json $O/controls-corruption.json
run size-collusion  tools/korea-buyer-share-size.py --bids $F --json $O/size-collusion.json
run size-corruption tools/korea-buyer-share-size.py --family corruption --bids $F --json $O/size-corruption.json
M=FLOOR-GAP,PRICE-RATIO
run ranges-collusion  tools/korea-curves.py --bids $F --measures $M,BUYER-SHARE,SUPPLIER-DEPENDENCE --counter $M --json $O/ranges-collusion.json
run ranges-corruption tools/korea-curves.py --bids $F --measures $M,BUYER-SHARE,SUPPLIER-DEPENDENCE --counter $M --family corruption --json $O/ranges-corruption.json
echo "research done $(date -Is)"
