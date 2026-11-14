#!/bin/bash
# Free DeepSeek (opencode) reads the rest, then rereads flagged rulings; Sol (prec-sol-reread, 16:08) gets what stays flagged.
set -e
cd /home/lasu/coding/contract-signals
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
M=opencode/deepseek-v4.1-flash-free
python3 -I $T --model $M --workers 8 --timeout 900
python3 -I $T --check
[ -s $O/to-sol.txt ] && python3 -I $T --model $M --workers 8 --timeout 900 --force --only $(cat $O/to-sol.txt)
python3 -I $T --check
echo ALL DONE DEEPSEEK
