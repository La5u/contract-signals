#!/bin/bash
# 2026-11-02 late: matched controls (Sol's review) and size-control fixes. Waits for the running controls job (PID 320726).
cd /home/lasu/coding/contract-signals || exit 1
while kill -0 320726 2>/dev/null; do sleep 10; done
run() { name=$1; shift; python3 -I "$@" > /home/lasu/.cache/contract-signals/korea/prep-1102/$name.txt 2>&1; echo "$name $(date -Is) exit $?"; }
run controls2-collusion tools/korea-bid-controls.py --bids /home/lasu/.cache/contract-signals/korea/bid-features-2026-11-02.sqlite --clear B12 --json /home/lasu/.cache/contract-signals/korea/prep-1102/controls2-collusion.json
run size2-collusion  tools/korea-buyer-share-size.py --bids /home/lasu/.cache/contract-signals/korea/bid-features-2026-11-02.sqlite --json /home/lasu/.cache/contract-signals/korea/prep-1102/size2-collusion.json
run size2-corruption tools/korea-buyer-share-size.py --family corruption --bids /home/lasu/.cache/contract-signals/korea/bid-features-2026-11-02.sqlite --json /home/lasu/.cache/contract-signals/korea/prep-1102/size2-corruption.json
run controls2-corruption tools/korea-bid-controls.py --family corruption --bids /home/lasu/.cache/contract-signals/korea/bid-features-2026-11-02.sqlite --json /home/lasu/.cache/contract-signals/korea/prep-1102/controls2-corruption.json
echo done $(date -Is)
