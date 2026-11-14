#!/bin/bash
# 2026-11-02: bid features with lots split by reserve price and each contract's own winner; label rates on old vs new
# features; then site checks and a Korean site build. Upload to Cloudflare stays the owner's step.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; O=$K/lots-1102; mkdir -p $O
OLD=$K/bid-features-2026-10-28.sqlite; NEW=$K/bid-features-2026-11-02.sqlite
step() { echo "$1 $(date -Is) exit $2"; }
[ -f $NEW ] || { python3 -I tools/korea-bid-features.py --out $NEW --workers 6 > $O/features.log 2>&1; step features $?; }
[ -f $NEW ] || exit 1
for fam in collusion corruption; do
  for v in old new; do F=$OLD; [ $v = new ] && F=$NEW
    python3 -I tools/korea-label-checks.py --family $fam --bids $F --json $O/checks-$fam-$v.json > $O/checks-$fam-$v.txt 2>&1; step "checks $fam $v" $?
  done
done
python3 -I tools/korea-site-checks.py --bids $NEW --workers 4 > $K/site-checks-2026-11-02.log 2>&1; step "site checks" $?
python3 tools/build-korea-site.py --bids $NEW > $K/build-site-2026-11-02b.log 2>&1; step "site build" $?
