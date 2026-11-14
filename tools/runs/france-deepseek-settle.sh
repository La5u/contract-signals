#!/bin/bash
# 2026-10-30: Codex out until 2026-11-04; DeepSeek (free) is the third reader for the Haiku/Luna disagreements and
# the 30-ruling Haiku rejection check that Terra did not reach. One worker (two gave opencode "database is locked").
cd /home/lasu/coding/contract-signals || exit 1
# 2026-10-30 10:00: owner subscribed to OpenCode Go; same model through opencode-go/, 3 workers.
B=~/.cache/contract-signals/france-admin
python3 tools/extract-france-admin-rulings.py --model opencode-go/deepseek-v4.1-flash --out $B/extract-deepseek --workers 3 --timeout 300 --only $(cat $B/extract-deepseek/settle-todo.txt)
echo "deepseek settle exit $? $(date -Is)"
