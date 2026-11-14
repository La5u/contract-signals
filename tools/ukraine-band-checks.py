#!/usr/bin/env python3
"""Research only: Korea's 2026-11-09 merge M2 and bid-count bands, out-of-country check on Ukraine
(research/calibration/untested-checks-plan.md, "Ukraine: Korea's 2026-11-09 merge and bid-count bands", fixed 2026-11-10).

M2 coordinated bids = K4 close submission or K5 tight bids (signal if either, clear only if both clear), on tenders with
2+ offers (deciding) and on all tenders; BID-COUNT 1, 3, 4-5, 6-10, 11+ from the cohort's `offers`. Offline: the
per-row candidate features (tools/ukraine-candidate-indicators.py) and the cohort rows. Statistics as
tools/propose-indicator-points.py, plus the 75th-percentile LR for checks below 1.

  python3 -I tools/ukraine-band-checks.py
"""
import gzip
import math
import json
import tempfile
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / 'research/labels'
pp = load('pp', 'tools/propose-indicator-points.py')
cand = load('cand', 'tools/ukraine-candidate-indicators.py')
SETS = {'amcu': ('ukraine-amcu-plus-linked', 'ukraine-amcu-one-per-case', ('collusion',)),
        'verdict': ('ukraine-verdict-plus-linked', 'ukraine-verdict-plus-linked-one-per-case', ('corruption', 'fraud'))}
BINS = {'BID-COUNT 1': (1, 1), 'BID-COUNT 3': (3, 3), 'BID-COUNT 4-5': (4, 5), 'BID-COUNT 6-10': (6, 10),
        'BID-COUNT 11+': (11, 10**9)}
CHECKS = ['M2 coordinated bids (2+ offers)', 'M2 coordinated bids (all)', *BINS]


def st(v):
    return {'status': 'unknown' if v is None else 'signal' if v else 'clear'}


def merged(a, b):
    if 'signal' in (a, b):
        return True
    return False if a == b == 'clear' else None


def features(name):
    cohort, _, _ = SETS[name]
    offers = {r['id']: r.get('offers') for r in json.loads(gzip.open(LABELS / f'{cohort}-cohort.json.gz').read())['rows']}
    out = []
    for r in json.loads((LABELS / f'{cohort}-candidate-features.json').read_text()):
        n = offers.get(r['id'])
        n = n if isinstance(n, int) and n >= 1 else None
        m2 = merged(r['checks']['K4 close-submission']['status'], r['checks']['K5 tight-bids']['status'])
        checks = {'M2 coordinated bids (all)': st(m2),
                  'M2 coordinated bids (2+ offers)': st(None if n is None or n < 2 else m2),
                  **{k: st(None if n is None else lo <= n <= hi) for k, (lo, hi) in BINS.items()}}
        out.append({**{k: r[k] for k in ('id', 'procedure', 'group', 'label', 'finality', 'buyerId')}, 'checks': checks})
    return out


def evaluate(rows):
    results = []
    for check in CHECKS:
        res = {'candidate': check, 'all': pp.analyse(rows, check)}
        for h in ('learn', 'check'):
            res[h + '_half'] = pp.analyse([r for r in rows if cand.half(r['buyer']) == h], check)
        lr = res['all'].get('lr_shrunk')
        if lr and lr < 1 and res['all']['combined']['buyers'] >= pp.MIN_BUYERS:
            q75 = pp.bootstrap(rows, check, 'combined', quantiles=(0.75,))[0]
            res['lr_q75'] = round(max(q75, lr), 3)
            res['negative_points'] = round(10 * math.log2(res['lr_q75']), 1) if res['lr_q75'] < 1 else 0.0  # pp.points floors at 0
        res['decision'] = pp.decide(res['all'])
        results.append(res)
    return results


def main():
    report, data = [], {}
    for name, (_, opc, positive) in SETS.items():
        feats = features(name)
        keep = {r['id'] for r in json.loads((LABELS / f'{opc}-candidate-features.json').read_text())}
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
            json.dump(feats, f)
        for variant in ('all tenders', 'one per case'):
            rows, skipped = pp.load_rows(f.name, None, positive)
            if variant == 'one per case':
                rows = [r for r in rows if 'comparison' in r['groups'] or r['id'] in keep]
            pos = [r for r in rows if 'combined' in r['groups']]
            res = evaluate(rows)
            data[f'{name}/{variant}'] = res
            neg = '\n'.join(f"  {r['candidate']}: LR at 75th percentile {r['lr_q75']}, negative points {r['negative_points']}"
                            for r in res if 'lr_q75' in r)
            report.append(f"## {name}, {variant}: {len(pos)} positives ({len({r['buyer'] for r in pos})} buyers), "
                          f"{sum('comparison' in r['groups'] for r in rows)} comparisons; left out: {skipped}\n\n"
                          f"{cand.table(res)}\n\nBelow 1:\n{neg or '  none'}\n")
        Path(f.name).unlink()
    out = ROOT / 'research/calibration/ukraine-band-checks'
    out.with_suffix('.md').write_text('\n'.join(report))
    out.with_suffix('.json').write_text(json.dumps({'plan': 'research/calibration/untested-checks-plan.md', 'results': data}, indent=1) + '\n')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
