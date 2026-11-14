#!/bin/bash
# After the first Haiku/Sonnet chain and the resumed download: Haiku reads the new rulings, Sonnet the new flagged ones.
set -e
cd /home/lasu/coding/contract-signals
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
while systemctl --user is-active -q prec-extract-claude; do sleep 60; done
while systemctl --user is-active -q prec-fetch-1022f; do sleep 60; done
python3 -I $T --model haiku --workers 12
[ -s $O/to-sol.txt ] && python3 -I $T --model sonnet --workers 8 --force --only $(cat $O/to-sol.txt)
python3 -I $T --check
echo ALL DONE 2
