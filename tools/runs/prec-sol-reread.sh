#!/bin/bash
# Second reading of flagged rulings with Sol after the Codex reset (saves Claude usage). Waits for the Haiku pass.
set -e
cd /home/lasu/coding/contract-signals
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
while systemctl --user is-active -q prec-haiku-reread; do sleep 60; done
python3 -I $T --check
[ -s $O/to-sol.txt ] && python3 -I $T --model gpt-6.1-sol --workers 20 --force --only $(cat $O/to-sol.txt)
python3 -I $T --check
python3 -I tools/match-korea-court-contracts.py
echo ALL DONE SOL
