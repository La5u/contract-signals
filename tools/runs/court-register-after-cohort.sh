#!/bin/bash
# Wait for the cohort build, then amendments, per-row checks and point proposals.
cd /home/lasu/coding/contract-signals || exit 1
while pgrep -f 'build-ukraine-verdict-cohort.py --input' >/dev/null; do sleep 30; done
echo "cohort done: $(tail -1 /tmp/sweep-cohort.log)"
python3 tools/fetch-verdict-contract-changes.py --cohort research/labels/ukraine-verdict-sweep-cohort.json.gz \
  --output research/labels/ukraine-verdict-sweep-contract-changes.json --download --budget 9000 > /tmp/sweep-amend.log 2>&1
echo "amendments exit $?"
node tools/analyze-ukraine-verdict-cohort.cjs research/labels/ukraine-verdict-sweep-cohort.json.gz /tmp/sweep-rows.json > research/calibration/ukraine-verdict-sweep-results.txt
echo "analysis exit $?"
python3 tools/propose-indicator-points.py /tmp/sweep-rows.json --changes research/labels/ukraine-verdict-sweep-contract-changes.json \
  --json research/calibration/ukraine-verdict-sweep-points.json > research/calibration/ukraine-verdict-sweep-points.md
echo "points exit $?"
echo PIPELINE DONE
