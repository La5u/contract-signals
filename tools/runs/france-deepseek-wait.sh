#!/bin/bash
# 2026-10-31: provider stopped answering (300 s timeouts from ruling ~3455). Probe every 10 min; resume the full run once a trivial call answers within 90 s.
while :; do
  if timeout 90 opencode run --pure -m ${MODEL:-opencode-go/deepseek-v4.1-flash} "Reply with the word OK" 2>/dev/null | grep -q OK; then
    echo "provider back $(date -Is)"; exec /home/lasu/coding/contract-signals/tools/runs/france-deepseek-full.sh
  fi
  echo "provider still down $(date -Is)"; sleep 600
done
