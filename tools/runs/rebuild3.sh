#!/bin/sh
cd /home/lasu/coding/contract-signals
for x in "ukraine-amcu-candidates.json ukraine-amcu-cohort-full.json.gz 5 ukraine-amcu-full-contract-changes.json" \
         "ukraine-verdict-sweep-reviewed.json ukraine-verdict-sweep-cohort.json.gz 3 ukraine-verdict-sweep-contract-changes.json"; do
  set -- $x
  echo "== build $2 $(date)"
  python3 tools/build-ukraine-verdict-cohort.py --input research/labels/$1 --output research/labels/$2 --download --budget 200000 --k 3 --scan-pages $3 --interval 1.0 2>&1 | tail -1
  python3 tools/fetch-verdict-contract-changes.py --cohort research/labels/$2 --output research/labels/$4 --download --budget 200000 2>&1 | head -1
done
echo "== done $(date)"
