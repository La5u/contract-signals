#!/bin/sh
cd /home/lasu/coding/contract-signals
while ps aux | grep -q '[b]uild-ukraine-verdict-cohort.py --input research/labels/ukraine-amcu-candidates.json'; do sleep 60; done
echo "== conviction cohort $(date)"
python3 tools/build-ukraine-verdict-cohort.py --input research/labels/ukraine-verdict-sweep-reviewed.json --output research/labels/ukraine-verdict-sweep-cohort.json.gz --download --budget 150000 --scan-pages 3 --k 3 --interval 0.5
echo "== conviction amendments $(date)"
python3 tools/fetch-verdict-contract-changes.py --cohort research/labels/ukraine-verdict-sweep-cohort.json.gz --output research/labels/ukraine-verdict-sweep-contract-changes.json --download --budget 150000
echo "== amcu amendments $(date)"
python3 tools/fetch-verdict-contract-changes.py --cohort research/labels/ukraine-amcu-cohort-full.json.gz --output research/labels/ukraine-amcu-full-contract-changes.json --download --budget 150000
echo "== done $(date)"
