#!/bin/bash
# Prozorro CDB feed index (all tenders: ids, buyer EDRPOU, method, status, dates; no contacts), resumable.
# Runs on the home server. Progress: /data/contract-signals/cache/ukraine/prozorro-feed-index/fetch.log
cd "$(dirname "$0")/../.." || exit 1
exec python3 tools/fetch-prozorro-feed-index.py /data/contract-signals/cache/ukraine/prozorro-feed-index
