#!/usr/bin/env python3
"""Research only: rate one measure from the row dump of tools/ukraine-pattern-checks.py without rerunning it.

Same procedure as that tool's rate(): comparison-percentile grid, nested case/buyer-held-out CV range
(tools/korea-curves.py cv_range / best_range, accepted when the mean held-out gain exceeds its SE), buyer-weighted
LR with case bootstrap (curves.rated). Works for any key in the dump, including the unrated controls
(_cobid_past, _buyer_past, _nbids).

  python3 tools/ukraine-dump-rate.py PREFIX KEY [KEY ...]
"""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load

curves = load('dump_curves', 'tools/korea-curves.py')


def rows_of(path):
    out = []
    for line in gzip.open(path, 'rt'):
        r = json.loads(line)
        r['groups'] = set(r['groups'])
        if r.get('weight') is None:
            r.pop('weight', None)  # the rating rows carried no weight key (curves default 1.0)
        r['case'] = None if r['case'] in ('None', '') else r['case']
        out.append(r)
    return out


def rate(rows, key):
    for r in rows:
        r['checks'].setdefault(key, None)  # absent = not computed = unknown
    d = curves.Data(rows, key)
    res = {'key': key, 'labelled_known': int(d.lab.sum()), 'comparison_known': int((~d.lab).sum()), 'cases': d.nc}
    if not d.lab.any() or not (~d.lab).any():
        return {**res, 'skip': 'no known values in both groups'}
    pct = np.unique(np.quantile(d.comp_x, np.arange(1, 100) / 100))
    cell, ncell = d.cells(pct), len(pct) + 1
    with np.errstate(divide='ignore', invalid='ignore'):
        matrix, folds = curves.cv_range(d, cell, ncell)
        if sum(f is not None for f in folds) < 2 or not np.isfinite(matrix).any():
            return {**res, 'skip': 'fewer than two scorable folds or no eligible range'}
        i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
        choices = [curves.best_range(d, cell, ncell, mask=d.fold != k) for k in range(curves.FOLDS)]
        gains = np.array([np.log(2) - f[a, b] for f, (a, b) in zip(folds, choices) if f is not None])
    mean, se = float(gains.mean()), float(gains.std(ddof=1) / np.sqrt(len(gains)))
    lo = -math.inf if i == 0 else float(pct[i - 1])
    hi = math.inf if j == ncell else float(pct[j - 1])
    rated = curves.rated(rows, key, [('chosen', lo, hi)])[0]
    return {**res, 'range': [lo, hi], 'cv_gain': mean, 'cv_se': se, 'cv_accepted': bool(mean > se),
            'labelled_rate': rated.get('combined', {}).get('rate'), 'comparison_rate': rated.get('comparison', {}).get('rate'),
            'lr': rated.get('lr_shrunk'), 'lr_ci': rated.get('lr_ci')}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('prefix')
    p.add_argument('keys', nargs='+')
    a = p.parse_args()
    for variant in ('all-tenders', 'one-per-case'):
        rows = rows_of(f'{a.prefix}-rows-{variant}.jsonl.gz')
        for key in a.keys:
            print(variant, json.dumps(rate(rows, key), default=str), flush=True)


if __name__ == '__main__':
    main()
