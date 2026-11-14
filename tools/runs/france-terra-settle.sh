#!/bin/bash
# 2026-10-30 (france-labels-plan.md, note 2026-10-30): Terra settles the 110 Haiku/Luna class disagreements and
# rereads 30 random Haiku rejection readings. Resumable.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model gpt-6.1-terra --out $B/extract-terra --workers 6 --only $(cat $B/extract-terra/settle-haiku-luna.txt $B/extract-terra/check-haiku-rejections.txt)
echo "terra settle exit $? $(date -Is)"
