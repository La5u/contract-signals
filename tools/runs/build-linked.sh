#!/bin/sh
cd /home/lasu/coding/contract-signals/research/labels
cd ../..
for x in "ukraine-verdict-sweep-plus-linked.json ukraine-verdict-plus-linked-cohort.json.gz 3 ukraine-verdict-plus-linked-contract-changes.json" \
         "ukraine-amcu-plus-linked.json ukraine-amcu-plus-linked-cohort.json.gz 5 ukraine-amcu-plus-linked-contract-changes.json"; do
  set -- $x
  echo "== build $2 $(date)"
  python3 tools/build-ukraine-verdict-cohort.py --input research/labels/$1 --output research/labels/$2 --download --budget 200000 --k 3 --scan-pages $3 --interval 0.7 2>&1 | tail -1
  python3 tools/fetch-verdict-contract-changes.py --cohort research/labels/$2 --output research/labels/$4 --download --budget 200000 2>&1 | head -1
done
echo "== done $(date)"
