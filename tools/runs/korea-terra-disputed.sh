#!/bin/bash
# 2026-10-28: Terra (high) settles the 42 rulings where Luna and DeepSeek/Haiku disagree on relevance, a result flip or amounts.
cd /home/lasu/coding/contract-signals || exit 1
P=/home/lasu/.cache/contract-signals/korea/prec
python3 tools/extract-korea-court-rulings.py --model gpt-6.1-terra --effort high --workers 6 --out $P/extract-terra-high-disputed --only $(cat $P/disputed-2026-10-28.txt)
echo "terra exit $? $(date -Is)"
