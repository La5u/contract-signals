#!/usr/bin/env python3
"""Bidder-count control for Ukrainian investigator pattern #15 (highest bid wins after every cheaper bid was rejected;
2026-11-13: 2.46 [2.26, 2.68], CV yes). Tenders with more bids have more chances of a rejected cheaper bid, and labelled
tenders may draw more bidders, so the pattern is re-rated, with the same pipeline, inside bid-count strata.

Runs tools/ukraine-pattern-checks.py offline (cached Prozorro reads only) with two wrappers: slim() also records the
number of identified bids per contract (in memory), and rate() additionally rates each stratum. Output: aggregate JSON
and markdown at --out (outside the repository); per-contract values are not written.

  python3 tools/ukraine-15-controls.py --out PREFIX [--temp DIR]
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STRATA = {'2 bids': (2, 2), '3 bids': (3, 3), '4-5 bids': (4, 5), '6+ bids': (6, 10 ** 9)}
CHECK = '15 '


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--temp', type=Path, default=Path.home() / '.cache/contract-signals/spill')
    a = p.parse_args()
    spec = importlib.util.spec_from_file_location('ukraine_pattern_checks', ROOT / 'tools/ukraine-pattern-checks.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    bids, out = {}, {}
    slim, rate = m.slim, m.rate

    def slim_counting(row, tender, register):
        r = slim(row, tender, register)
        bids[row['id']] = len(r['bids'])
        return r

    def rate_strata(features, values, cases, keep, variant, temp, progress):
        for name, (lo, hi) in STRATA.items():
            sub = [f for f in features if lo <= bids.get(f['id'], 0) <= hi]
            _, _, results = rate(sub, values, cases, keep, variant, temp, progress)
            got = next(r for r in results if r['candidate'].startswith(CHECK))
            out[f'{variant} | {name}'] = {k: got.get(k) for k in ('range', 'cv_accepted', 'all', 'labelled_rows',
                                                                    'comparison_rows')}
            al = got.get('all') or {}
            print(f"| {variant} | {name} | {got.get('range')} | {got.get('cv_accepted')} | "
                  f"{al.get('combined', {}).get('tender_hits')}/{al.get('combined', {}).get('tenders')} | "
                  f"{al.get('comparison', {}).get('tender_hits')}/{al.get('comparison', {}).get('tenders')} | "
                  f"{al.get('lr_shrunk')} {al.get('lr_ci')} |", file=sys.stderr, flush=True)
        return rate(features, values, cases, keep, variant, temp, progress)

    m.slim, m.rate = slim_counting, rate_strata
    sys.argv = ['ukraine-pattern-checks.py', '--out', str(a.out) + '-full', '--temp', str(a.temp),
                '--status', str(a.out) + '-status.json']
    m.main()
    Path(str(a.out) + '.json').write_text(json.dumps(out, indent=1, default=str) + '\n')


if __name__ == '__main__':
    main()
