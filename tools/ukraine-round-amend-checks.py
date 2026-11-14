#!/usr/bin/env python3
"""Research only: Ukrainian round numbers, amendments and bid counts (research/calibration/untested-checks-plan.md,
"Ukraine: round numbers, amendments and bid counts", fixed 2026-10-28).

A1/A1b/A1c whole-percent increase signed -> final, A3/A4 round signed amount, A5/A6 round expected value of the
awarded lot, G5 3+ active changes, G6 increase > 20 %, B2 two or three offers. Court convictions and AMCU bid rigging,
all linked tenders and one tender per case; competitive procedures and eligible finality only. Offline: cohort rows,
the cached tender records and the contract-change files. Same statistics as tools/propose-indicator-points.py.
"""
import argparse
import gzip
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / 'research/labels'
CACHE = Path.home() / '.cache/contract-signals/labels/verdict-cohort'

pp = load('pp', 'tools/propose-indicator-points.py')
cand = load('cand', 'tools/ukraine-candidate-indicators.py')
vc = load('verdict_cohort', 'tools/build-ukraine-verdict-cohort.py')

SETS = {  # name: (cohort, changes, one-per-case ids from, positive labels)
    'verdict': ('ukraine-verdict-plus-linked', 'ukraine-verdict-plus-linked', 'ukraine-verdict-plus-linked-one-per-case',
                ('corruption', 'fraud')),
    'amcu': ('ukraine-amcu-plus-linked', 'ukraine-amcu-plus-linked', 'ukraine-amcu-one-per-case', ('collusion',)),
}
CHECKS = ('A1 round-percentage increase', 'A1b any whole-percent increase', 'A1c round-percentage increase, not +10/+20 %',
          'A3 round amount (1 digit)', 'A4 round amount (2 digits)', 'A5 round budget (1 digit)',
          'A6 round budget (2 digits)', 'G5 3+ amendments', 'G6 amount increase > 20 %', 'B2 two or three bids')
MIN_BUDGET = 100


def kopecks(x):
    return int(round(float(x) * 100)) if isinstance(x, (int, float)) and x > 0 else None


def significant_digits(k):
    return len(str(k).rstrip('0')) if k else None


def whole_percent(a, b):
    """(whole percent or None, small-ratio) of an increase a -> b in kopecks; small-ratio when b/a is p/q, q <= 9."""
    exact = (b - a) * 100 % a == 0
    return ((b - a) * 100 // a if exact else None), Fraction(b, a).denominator <= 9


def expected_value(f, row):
    r = f.fetch(vc.bc.tender_url(row['procedureId']))
    if not r or r['status'] != 200:
        return None
    t = json.loads(r['body'])['data']
    lots = {lot.get('id'): lot for lot in t.get('lots') or []}
    v = (lots[row['lotId']].get('value') if row.get('lotId') in lots else t.get('value')) or {}
    return v.get('amount') if v.get('currency', 'UAH') == 'UAH' else None


def features(row, change, budget):
    def st(v):
        return {'status': 'unknown' if v is None else 'signal' if v else 'clear'}
    signed = kopecks((change or {}).get('signedAmount') or row.get('amount'))
    final = kopecks((change or {}).get('finalAmount')) if change else None
    step = None
    if signed and final:
        step = whole_percent(signed, final) if final > signed else (None, True)
    pct, small = step if step else (None, None)
    rising = pct is not None and pct >= 1
    digits = significant_digits(signed)
    b = kopecks(budget) if budget and budget >= MIN_BUDGET else None
    offers = row.get('offers')
    return {
        CHECKS[0]: st(None if step is None else rising and not small),
        CHECKS[1]: st(None if step is None else rising),
        CHECKS[2]: st(None if step is None else rising and not small and pct not in (10, 20)),
        CHECKS[3]: st(None if digits is None else digits == 1),
        CHECKS[4]: st(None if digits is None else digits == 2),
        CHECKS[5]: st(None if b is None else significant_digits(b) == 1),
        CHECKS[6]: st(None if b is None else significant_digits(b) == 2),
        CHECKS[7]: st(None if change is None else change['changes'] >= 3),
        CHECKS[8]: st(None if not (signed and final) else final >= 1.2 * signed),
        CHECKS[9]: st(None if not isinstance(offers, int) or offers < 1 else offers in (2, 3)),
    }


def build(name):
    cohort, changes, _, _ = SETS[name]
    rows = json.loads(gzip.open(LABELS / f'{cohort}-cohort.json.gz').read())['rows']
    ch = {r['id']: r.get('features') for r in json.loads((LABELS / f'{changes}-contract-changes.json').read_text())['rows']}
    f = vc.bc.Fetcher(CACHE, budget=0, network=False, prior=0, opener=vc.opener)
    out = []
    for r in rows:
        out.append({'id': r['id'], 'procedure': r.get('procedure'), 'group': r.get('group'), 'label': r['label'],
                    'finality': r.get('finality'), 'buyerId': r.get('buyerId'),
                    'checks': features(r, ch.get(r['id']), expected_value(f, r))})
    return out


def evaluate(rows):
    results = []
    for check in CHECKS:
        res = {'candidate': check, 'all': pp.analyse(rows, check)}
        for h in ('learn', 'check'):
            res[h + '_half'] = pp.analyse([r for r in rows if cand.half(r['buyer']) == h], check)
        res['decision'] = pp.decide(res['all'])
        results.append(res)
    return results


def heaping(rows):
    """Share of each round-number check among comparison tenders, before any label is read."""
    comp = [r for r in rows if r['label'] == 'comparison' and r.get('procedure') not in pp.NON_COMPETITIVE]
    lines = []
    for c in CHECKS[3:7]:
        known = [r for r in comp if r['checks'][c]['status'] != 'unknown']
        hits = sum(r['checks'][c]['status'] == 'signal' for r in known)
        lines.append(f'  {c}: {hits}/{len(known)} = {hits / len(known):.1%}' if known else f'  {c}: no data')
    return '\n'.join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--sets', default='verdict,amcu')
    p.add_argument('--out', default=str(ROOT / 'research/calibration/ukraine-round-amend'), help='prefix for .md and .json')
    args = p.parse_args(argv)
    report, data = [], {}
    for name in args.sets.split(','):
        _, _, opc, positive = SETS[name]
        feats = build(name)
        path = LABELS / f'ukraine-{name}-round-amend-features.json'  # git-ignored like the other per-row files
        path.write_text(json.dumps(feats) + '\n')
        keep = {r['id'] for r in json.loads((LABELS / f'{opc}-candidate-features.json').read_text())}
        report.append(f'# {name}\n\nComparison tenders (competitive), share of round amounts before labels:\n{heaping(feats)}\n')
        for variant in ('all tenders', 'one per case'):
            rows, skipped = pp.load_rows(path, None, positive)
            if variant == 'one per case':
                rows = [r for r in rows if 'comparison' in r['groups'] or r['id'] in keep]
            pos = [r for r in rows if 'combined' in r['groups']]
            res = evaluate(rows)
            data[f'{name}/{variant}'] = res
            report.append(f"## {name}, {variant}: {len(pos)} positives ({len({r['buyer'] for r in pos})} buyers), "
                          f"{sum('comparison' in r['groups'] for r in rows)} comparisons; left out: {skipped}\n\n{cand.table(res)}\n")
    Path(args.out + '.md').write_text('\n'.join(report))
    Path(args.out + '.json').write_text(json.dumps({'plan': 'research/calibration/untested-checks-plan.md', 'results': data}, indent=1) + '\n')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
