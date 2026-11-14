#!/bin/bash
# 2026-10-31: owner: finish the rulings DeepSeek did not reach with Luna/Terra. Never the first reader again:
# Luna-read rulings go to Terra (first: they measure Luna's X rate), Haiku-read ones to Luna. Resumable.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model gpt-6.1-terra --out $B/extract-terra --workers 6 --only $(cat $B/extract-terra/full-todo.txt)
echo "terra rest exit $? $(date -Is)"
python3 tools/extract-france-admin-rulings.py --model gpt-6-luna --out $B/extract-luna --workers 6 --only $(cat $B/extract-luna/full-todo.txt)
echo "luna rest exit $? $(date -Is)"
