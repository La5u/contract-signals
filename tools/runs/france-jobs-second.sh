#!/bin/bash
cd /home/lasu/coding/contract-signals || exit 1
D=~/.cache/contract-signals/france-judilibre
python3 tools/extract-france-criminal-rulings.py --model opencode-go/deepseek-v4-pro --workers 2 --timeout 1200 --out $D/extract-deepseek-pro --only $(cat $D/extract-deepseek/to-second.txt)
echo "second exit $? $(date -Is)"
