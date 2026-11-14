#!/bin/bash
# Court rulings and contracts back to 1995 (owner 2026-10-27; the PPS contract API starts in 1995): fetch 1995-1999
# rulings, finish the Luna read cut by the Codex limit, check, then relink against 2010+ and, separately, 1995-2009.
cd /home/lasu/coding/contract-signals || exit 1
P=$HOME/.cache/contract-signals/korea/prec
K=$HOME/.cache/contract-signals/korea
echo "start $(date -Is)"
python3 -I tools/fetch-korea-lawgokr.py --target prec --since 1995 --skip-kinds 세무 가사 특허 --workers 2 > $P/fetch-1995-2026-10-27.log 2>&1
echo "fetch 1995 exit $? $(date -Is): $(ls $P/decisions | wc -l) rulings; $(tail -1 $P/fetch-1995-2026-10-27.log)"
# Codex resets 22:58; retry until luna answers
until timeout 120 luna "reply ok" > /dev/null 2>&1; do sleep 300; done
echo "codex back $(date -Is)"
python3 tools/extract-korea-court-rulings.py --workers 8 > $P/extract-1995-2026-10-27.log 2>&1
code=$?; echo "extract exit $code $(date -Is)"; tail -2 $P/extract-1995-2026-10-27.log
grep -q 'usage limit' $P/extract-1995-2026-10-27.log && echo "Codex usage limit hit again: rerun the extract after the reset"
python3 tools/extract-korea-court-rulings.py --check
python3 -I tools/match-korea-court-contracts.py > $P/relink-1995-2026-10-27.log 2>&1; echo "relink exit $? $(date -Is)"
tail -14 $P/relink-1995-2026-10-27.log
while pgrep -f "fetch-korea-opnstd-contracts.py" > /dev/null; do sleep 120; done
echo "contracts done $(date -Is)"; tail -2 $K/opnstd-pre2010.log $K/opnstd-1990s.log
python3 tools/normalize-korea-opnstd.py --source $K/opnstd-contracts-pre2010 --db $K/opnstd-pre2010.sqlite > $K/normalize-pre2010.log 2>&1
echo "normalize exit $? $(date -Is)"; tail -3 $K/normalize-pre2010.log
python3 -I tools/match-korea-court-contracts.py --db $K/opnstd.sqlite $K/opnstd-pre2010.sqlite \
  --out $P/extract/links-with-pre2010.jsonl --days-out $K/bids-court-days-with-pre2010.txt > $P/relink-pre2010-2026-10-27.log 2>&1
echo "relink with pre-2010 exit $? $(date -Is)"; tail -14 $P/relink-pre2010-2026-10-27.log
echo "done $(date -Is)"
