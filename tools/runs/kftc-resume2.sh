#!/usr/bin/env bash
# After the 19:31 Codex reset: Sol on the decisions Luna left mostly empty that Sol hasn't redone yet, then the matcher.
set -uo pipefail
cd /home/lasu/coding/contract-signals
X=$HOME/.cache/contract-signals/korea/ftc/extract
mapfile -t todo < <(grep -v '^$' "$X/sol-todo.txt")
python3 tools/extract-korea-kftc-tenders.py --model gpt-6.1-sol --workers 8 --only "${todo[@]}" --force
python3 tools/match-korea-kftc-tenders.py
