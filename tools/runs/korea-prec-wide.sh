#!/bin/bash
# Wider court-ruling search (2026-10-27): wait for the law.go.kr fetch, read new rulings with Luna, check, relink.
cd /home/lasu/coding/contract-signals || exit 1
P=$HOME/.cache/contract-signals/korea/prec
echo "start $(date -Is)"
while pgrep -f fetch-korea-lawgokr.py > /dev/null; do sleep 60; done
echo "fetch done $(date -Is): $(ls $P/decisions | wc -l) rulings; $(tail -1 $P/fetch-wide-2026-10-27.log)"
# second pass (owner 2026-10-27: older rulings show the same tactics): 2000-2009 and undated (0001.01.01) rulings
python3 -I tools/fetch-korea-lawgokr.py --target prec --since 2000 --skip-kinds 세무 가사 특허 --workers 2 > $P/fetch-2000s-2026-10-27.log 2>&1
echo "fetch 2000s exit $? $(date -Is): $(ls $P/decisions | wc -l) rulings; $(tail -1 $P/fetch-2000s-2026-10-27.log)"
cp -a $P/extract/links.jsonl $P/extract/links-before-wide-2026-10-27.jsonl
python3 tools/extract-korea-court-rulings.py --workers 8 > $P/extract-wide-2026-10-27.log 2>&1
code=$?; echo "extract exit $code $(date -Is)"; tail -2 $P/extract-wide-2026-10-27.log
grep -q 'usage limit' $P/extract-wide-2026-10-27.log && echo "Codex usage limit hit: rerun the extract after the reset"
python3 tools/extract-korea-court-rulings.py --check
python3 -I tools/match-korea-court-contracts.py > $P/relink-wide-2026-10-27.log 2>&1; echo "relink exit $? $(date -Is)"
tail -14 $P/relink-wide-2026-10-27.log
echo "done $(date -Is)"
