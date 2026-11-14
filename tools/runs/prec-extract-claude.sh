#!/bin/bash
# Court rulings while Codex is out of usage: Haiku reads all, then Sonnet rereads the flagged ones. Resumable.
set -e
cd /home/lasu/coding/contract-signals
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
python3 -I $T --model haiku --workers 12
while systemctl --user is-active -q prec-fetch-1022e; do sleep 60; done
python3 -I $T --model haiku --workers 12
[ -s $O/to-sol.txt ] && python3 -I $T --model sonnet --workers 8 --force --only $(cat $O/to-sol.txt)
python3 -I $T --check
echo ALL DONE
