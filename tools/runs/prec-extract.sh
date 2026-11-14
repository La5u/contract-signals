#!/bin/bash
# Court rulings: Luna reads all, then Sol rereads the flagged ones. Stops at the usage limit; rerun resumes.
set -e
cd /home/lasu/coding/contract-signals
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
python3 -I $T --workers 40
while systemctl --user is-active -q prec-fetch-1022f; do sleep 60; done
python3 -I $T --workers 40
[ -s $O/to-sol.txt ] && python3 -I $T --model gpt-6.1-sol --workers 20 --force --only $(cat $O/to-sol.txt)
python3 -I $T --check
echo ALL DONE
