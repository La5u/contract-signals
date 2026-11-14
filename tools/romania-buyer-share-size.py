#!/usr/bin/env python3
"""Research only: are the Romanian size-related checks (RO2 buyer share, N4 supplier dependence) more than size?

Rows: the decision rule of tools/romania-bid-rigging-checks.py (weighted by appeal outcome, all procedures, totals of
the 2026-10-28 amendment), written by its `--rows` option. Size control as for Ukraine, Colombia and Korea
(research/calibration/romania-bid-rigging-plan.md, amendment 2026-10-29): the comparisons' rate in each value band,
weighted by the rigged contracts' band mix (direct standardisation, tools/ukraine-buyer-share-size.py). Bands:
comparison-value percentiles 50/80/90/95/98/99 (RON). Points basis: rigged contracts banded at value / 1.3 (owner,
2026-10-20: prices assumed inflated x1.3); the uninflated basis is reported. Changes no score, weight or dataset.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

size = load('ua_size', 'tools/ukraine-buyer-share-size.py')
pp = size.pp
CHECKS = ['RO2 buyer share >= 5 %', 'N4 supplier dependence >= 25 %']
QUANTILES = (0.5, 0.8, 0.9, 0.95, 0.98, 0.99)
NAMES = ['<p50', 'p50-80', 'p80-90', 'p90-95', 'p95-98', 'p98-99', '>=p99']


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('rows', type=Path, help='output of romania-bid-rigging-checks.py --rows')
    p.add_argument('--json')
    args = p.parse_args(argv)
    rows = json.loads(args.rows.read_text())['decision_rule']
    out = size.size_control(rows, CHECKS, 'RON', QUANTILES, NAMES)
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
