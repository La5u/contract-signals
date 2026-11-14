#!/bin/bash
# Resumable; retries each 30 min when Codex's limit hits.
cd /home/lasu/coding/contract-signals || exit 1
B=~/.cache/contract-signals/france-admin
for i in $(seq 1 40); do
  python3 tools/extract-france-appeal-effects.py --input $B/finality-2026-11-02/finality.jsonl --workers 4 && { echo "effects done $(date -Is)"; exit 0; }
  echo "attempt $i stopped $(date -Is)"; sleep 1800
done
