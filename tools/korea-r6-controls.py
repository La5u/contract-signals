#!/usr/bin/env python3
"""Confounder controls for the Korean measure 'R6 last version elapsed days' (days from signing to the latest version of a
works contract), whose range [343, inf) held on the frozen holdout (2026-11-14: 3.10 [1.29, 6.18]).

Long or multi-year works get more and later versions, and labelled (KFTC/court) contracts are older, so they had more time to
collect versions before the data ends. The chosen range is re-rated, unchanged, inside subsets that remove each explanation:
single-year contracts only (term type 신규(단기)), contracts signed at least 3 years before the data end, planned duration
known and at most a year, and all three together. Rated on all rows and on the frozen fold 0 (labels: case hash, comparisons:
buyer hash), with the existing curve rating.

  python3 tools/korea-r6-controls.py CONTRACTS.tsv.gz --out RESULT.json [--lo 343]
"""
import argparse
import datetime as dt
import gzip
import csv
import importlib.util
import json
import math
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = Path.home() / '.cache/contract-signals/korea/opnstd.sqlite'
NAME = 'R6 last version elapsed days'
DATA_END = dt.date(2026, 9, 1)


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


curves = load('korea_r6_curves', 'korea-curves.py')


def planned_days(period, signed):
    """period holds either an end date (YYYY-MM-DD) or a number of days; anything else is unknown."""
    if not period or not signed:
        return None
    try:
        return (dt.date.fromisoformat(period[:10]) - dt.date.fromisoformat(signed[:10])).days
    except ValueError:
        pass
    try:
        n = float(period)
        return n if n > 0 else None
    except ValueError:
        return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tsv', type=Path)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--lo', type=float, default=343.0)
    a = p.parse_args()
    rows = []
    with gzip.open(a.tsv, 'rt', encoding='utf-8') as f:
        for x in csv.DictReader(f, delimiter='\t'):
            v = x[NAME]
            if v == '':
                continue
            rows.append(dict(id=x['id'], buyer=x['buyer'], case=x['case'] or None, weight=float(x['weight']),
                             groups=['combined'] if x['group'] == 'label' else ['comparison'],
                             checks={NAME: float(v), '_amount': float(x['value'] or 0)}))
    con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    for r in rows:
        got = con.execute('SELECT term_type, period, signed FROM versions WHERE cntrct_no=? ORDER BY ord LIMIT 1',
                          (r['id'],)).fetchone()
        term, period, signed = got if got else (None, None, None)
        r['term'] = term
        r['signed'] = signed
        r['planned'] = planned_days(period, signed)
    cutoff = (DATA_END - dt.timedelta(days=3 * 365)).isoformat()
    subsets = {
        'all': lambda r: True,
        'single-year (신규(단기))': lambda r: r['term'] == '신규(단기)',
        'signed >= 3 years before data end': lambda r: (r['signed'] or '9') < cutoff,
        'planned duration known, <= 365 days': lambda r: r['planned'] is not None and r['planned'] <= 365,
        'all three': lambda r: r['term'] == '신규(단기)' and (r['signed'] or '9') < cutoff
                               and r['planned'] is not None and r['planned'] <= 365,
    }

    # Amount as a stand-in for duration (bigger works run longer; size is a control here, never scored): quartiles of
    # the comparison amounts, each rated on its own.
    import numpy as np
    cuts = np.quantile([r['checks']['_amount'] for r in rows if 'comparison' in r['groups']], [0.25, 0.5, 0.75])
    edges = [-math.inf, *map(float, cuts), math.inf]
    for q in range(4):
        subsets[f'amount quartile {q + 1}'] = lambda r, lo=edges[q], hi=edges[q + 1]: lo <= r['checks']['_amount'] < hi
        subsets[f'single-year, amount quartile {q + 1}'] = (lambda r, lo=edges[q], hi=edges[q + 1]:
                                                            r['term'] == '신규(단기)' and lo <= r['checks']['_amount'] < hi)

    def fold(r):
        return curves.fold_of(r['case'] if 'combined' in r['groups'] else r['buyer'])

    out = {}
    print(f'| Subset | Split | Labelled (n) | Comparisons (n) | Labelled share | Comparison share | LR [95%] |')
    print('|---|---|---|---|---|---|---|')
    for label, keep in subsets.items():
        for split, test in (('all folds', lambda r: True), ('frozen fold 0', lambda r: fold(r) == 0)):
            sel = [r for r in rows if keep(r) and test(r)]
            nl = sum('combined' in r['groups'] for r in sel)
            nc = len(sel) - nl
            res = curves.rated(sel, NAME, [('chosen', a.lo, math.inf)])[0] if nl and nc else {}
            out[f'{label} | {split}'] = dict(labelled=nl, comparisons=nc, rated=res)
            print(f"| {label} | {split} | {nl} | {nc} | {res.get('combined', {}).get('rate')} | "
                  f"{res.get('comparison', {}).get('rate')} | {res.get('lr_shrunk')} {res.get('lr_ci')} |", flush=True)
    a.out.write_text(json.dumps(out, indent=1, default=float) + '\n')


if __name__ == '__main__':
    main()
