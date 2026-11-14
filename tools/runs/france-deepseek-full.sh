#!/bin/bash
# 2026-10-30: owner: DeepSeek second reading of every ruling (OpenCode Go). Rulings without a DeepSeek reading are in
# extract-deepseek/full-todo.txt; the extractor skips those already done, so rerunning this resumes.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model ${MODEL:-opencode-go/deepseek-v4.1-flash} --out $B/extract-deepseek --workers ${WORKERS:-6} --timeout 300 --only $(cat $B/extract-deepseek/full-todo.txt)
echo "deepseek full exit $? $(date -Is)"
