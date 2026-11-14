#!/bin/bash
# 2026-10-30 (france-labels-plan.md, note 2026-10-30): Haiku second reading of 605 Luna A/C wins into extract-haiku/,
# then Haiku first reading of the selected rejections (809 no-harm + 500 sample) into extract/. Resumable.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model haiku --out $B/extract-haiku --workers 4 --timeout 600 --only $(cat $B/extract/to-haiku.txt)
echo "haiku second exit $? $(date -Is)"
python3 tools/extract-france-admin-rulings.py --model haiku --workers 4 --timeout 600 --only $(cat $B/extract/rejections-noharm.txt $B/extract/rejections-sample.txt)
echo "haiku rejections exit $? $(date -Is)"
