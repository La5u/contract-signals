#!/bin/sh
# Rebuild both cohorts and their amendments; retry a step while it stopped on a network failure or throttling.
cd /home/lasu/coding/contract-signals
stopped() {  # did the cohort's last note record a stop?
  python3 -c "import gzip,json,sys;n=json.load(gzip.open(sys.argv[1]))['summary']['notes'];sys.exit(0 if n and isinstance(n[-1],str) else 1)" "$1"
}
build() {  # input output scan-pages
  for try in 1 2 3 4 5 6; do
    echo "== build $2 try $try $(date)"
    python3 tools/build-ukraine-verdict-cohort.py --input "$1" --output "$2" --download --budget 200000 --k 3 --scan-pages "$3" --interval 0.7 2>&1 | tail -2
    stopped "$2" || return 0
    sleep 900
  done
}
amend() {  # cohort output
  for try in 1 2 3 4 5 6; do
    echo "== amendments $2 try $try $(date)"
    python3 tools/fetch-verdict-contract-changes.py --cohort "$1" --output "$2" --download --budget 200000 > /tmp/amend.log 2>&1
    head -1 /tmp/amend.log
    grep -q 'network failure\|throttled\|cap' /tmp/amend.log || return 0
    sleep 900
  done
}
build research/labels/ukraine-amcu-candidates.json research/labels/ukraine-amcu-cohort-full.json.gz 5
build research/labels/ukraine-verdict-sweep-reviewed.json research/labels/ukraine-verdict-sweep-cohort.json.gz 3
amend research/labels/ukraine-verdict-sweep-cohort.json.gz research/labels/ukraine-verdict-sweep-contract-changes.json
amend research/labels/ukraine-amcu-cohort-full.json.gz research/labels/ukraine-amcu-full-contract-changes.json
echo "== done $(date)"
