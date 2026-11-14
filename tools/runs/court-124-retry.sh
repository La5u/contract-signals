#!/bin/bash
# 2026-10-28: finish the second readings of the 124 rulings Terra reread.
# Luna into extract-luna-124 once Codex resets (15:11); DeepSeek failures retried, one worker, once the free tier answers again.
cd /home/lasu/coding/contract-signals || exit 1
P=$HOME/.cache/contract-signals/korea/prec; L=$P/extract/to-terra-2026-10-28.txt
while pgrep -f 'extract-deepseek-124 ' > /dev/null; do sleep 30; done
(
  while [ "$(date +%H%M)" -lt 1512 ]; do sleep 60; done
  python3 tools/extract-korea-court-rulings.py --model gpt-6-luna --workers 8 --out $P/extract-luna-124 --only $(cat $L) > $P/extract-luna-124-b.log 2>&1
  echo "luna exit $? $(date -Is)"
) &
for i in $(seq 36); do
  if echo "Reply with: ok" | timeout 90 opencode run --pure -m opencode/deepseek-v4.1-flash-free 2>/dev/null | grep -q ok; then
    echo "deepseek back $(date -Is)"
    python3 tools/extract-korea-court-rulings.py --model opencode/deepseek-v4.1-flash-free --workers 1 --timeout 300 --out $P/extract-deepseek-124 --only $(cat $L) > $P/extract-deepseek-124-b.log 2>&1
    echo "deepseek exit $? $(date -Is)"; break
  fi
  sleep 600
done
wait
python3 -I /home/lasu/coding/contract-signals/tools/compare-court-readers.py $P/extract $P/extract-deepseek-124 $L > $P/compare-terra-deepseek-124.tsv
python3 -I /home/lasu/coding/contract-signals/tools/compare-court-readers.py $P/extract-luna-124 $P/extract $L > $P/compare-luna-terra-124.tsv
echo "done $(date -Is)"
