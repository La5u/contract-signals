#!/usr/bin/env python3
"""Frozen-holdout confirmation of the Korean continuous investigator-pattern measures (owner rule 2026-11-11: design on
case-hash folds 1-4, confirm on fold 0). For each measure in a korea-pattern-checks / korea-pattern-bids TSV, the range is
chosen exactly as korea-pattern-checks.rate() chooses it, but on the design rows only (labels whose case hashes to folds
1-4, comparisons whose buyer does), and then rated, unchanged, on fold 0.

  python3 tools/korea-pattern-holdout.py MEASURES.tsv.gz [MORE.tsv.gz ...] --out RESULT.json [--only NAME ...]
"""
import argparse
import csv
import gzip
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kpc = load('korea_pattern_checks', 'korea-pattern-checks.py')
curves = load('korea_holdout_curves', 'korea-curves.py')
np = curves.np


def read(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        names = [n for n in reader.fieldnames[8:] if n not in kpc.BINARY]
        rows = []
        for x in reader:
            checks = {k: kpc.number(x[k]) for k in names}
            checks['_amount'] = kpc.number(x['value'])
            rows.append(dict(id=x['id'], buyer=x['buyer'], case=x['case'] or None, weight=float(x['weight']),
                             groups=['combined'] if x['group'] == 'label' else ['comparison'], checks=checks))
    return names, rows


def fold(r):
    return curves.fold_of(r['case'] if 'combined' in r['groups'] else r['buyer'])


def choose(rows, name):
    """korea-pattern-checks.rate() range choice on the given rows: (lo, hi, accepted, gain, se) or a reason."""
    d = curves.Data(rows, name)
    if not d.lab.any() or d.lab.all():
        return 'missing labelled or comparison values'
    pct = np.unique(np.quantile(d.comp_x, np.arange(1, 100) / 100))
    cell, ncell = d.cells(pct), len(pct) + 1
    support = sum(np.any(d.lab & (d.fold == k)) and np.any(~d.lab & (d.fold == k)) for k in range(curves.FOLDS))
    if support < 2:
        return 'fewer than two scorable folds'
    matrix, folds = curves.cv_range(d, cell, ncell)
    if not np.isfinite(matrix).any():
        return 'no eligible enriched interval'
    i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
    gains = []
    for k, f in enumerate(folds):
        if f is not None:
            a, b = curves.best_range(d, cell, ncell, mask=d.fold != k)
            gains.append(float(np.log(2) - f[a, b]))
    mean = float(np.mean(gains))
    se = float(np.std(gains, ddof=1) / np.sqrt(len(gains))) if len(gains) > 1 else math.inf
    lo = -math.inf if i == 0 else float(pct[i - 1])
    hi = math.inf if j == ncell else float(pct[j - 1])
    return lo, hi, bool(np.isfinite(mean) and np.isfinite(se) and mean > se), mean, se


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tsv', nargs='+', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--only', nargs='*', help='measure names to test (default all continuous)')
    a = p.parse_args()
    results = {}
    print('| Measure | Design [a, b) | Design CV accepts | Holdout labelled share | Holdout comparison share | Holdout LR [95%] |')
    print('|---|---|---|---|---|---|')
    for path in a.tsv:
        names, rows = read(path)
        design = [r for r in rows if fold(r) != 0]
        holdout = [r for r in rows if fold(r) == 0]
        for name in names:
            if a.only and name not in a.only:
                continue
            got = choose([r for r in design if r['checks'][name] is not None], name)
            if isinstance(got, str):
                results[name] = dict(reason=got)
                print(f'| {name} | {got} | | | | |', flush=True)
                continue
            lo, hi, accepted, gain, se = got
            known = [r for r in holdout if r['checks'][name] is not None]
            res = curves.rated(known, name, [('chosen', lo, hi)])[0] if any('combined' in r['groups'] for r in known) else {}
            results[name] = dict(design_interval=[lo, hi], design_accepted=accepted, design_gain=gain, design_gain_se=se,
                                 holdout=res, holdout_labelled=sum('combined' in r['groups'] for r in known),
                                 holdout_comparison=sum('comparison' in r['groups'] for r in known))
            lab, com = res.get('combined', {}), res.get('comparison', {})
            print(f"| {name} | [{lo:.6g}, {hi:.6g}) | {accepted} | {lab.get('rate')} | {com.get('rate')} | "
                  f"{res.get('lr_shrunk')} {res.get('lr_ci')} |", flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(results, indent=1, default=float) + '\n')


if __name__ == '__main__':
    main()
