#!/bin/bash
# 2026-10-29: second reading of the 1,111 French wins in extract/to-second.txt with Terra medium
# (DeepSeek free tier is at its usage limit). Resumable: rerun after a Codex usage-limit stop.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model gpt-6.1-terra --out $B/extract-terra --workers 6 --only $(cat $B/extract/to-second.txt)
echo "terra second exit $? $(date -Is)"
