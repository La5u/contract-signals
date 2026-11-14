#!/usr/bin/env python3
"""Research only (owner 2026-11-12: "test whether both indicators perform better than just one, and by how much").

The site counts, per family, only the heaviest signal, and adds the families. This checks both halves of that rule on
the labelled Korean contracts: for a pair of checks A and B, how much more frequent is a contract with BOTH signals
among labelled contracts than among the same offices' other contracts, compared with A alone and B alone?

  site rule within a family:  both = max(A, B)        (the second signal adds nothing)
  site rule across families:  both = A + B            (points add)

Rows: tools/korea-case-placebo.py export files (tools/runs/korea-eb-export-1111.sh; pooled rigging + court labels,
one status letter per check: s signal, c clear, u unknown), read side by side. Per pair, only rows where both checks
are known. Ratios are buyer-weighted as in tools/korea-eb-rating.py: each labelled office counts once (its labelled
contracts weighted by label weight), its comparison rate is (h + 1/2) / (n + 1) over its other contracts, and
LR = sum of offices' labelled rates / sum of their comparison rates. Points = 10 x log2 LR. Raw ratios: no control
for contract value, type or period and no shrinkage, so they are larger than the site's points; the comparison of
"both" with "A alone" and "B alone" is what matters. Intervals: 1,000 resamples of labelled offices.

  python3 -I tools/korea-combo-check.py ROWS-0.tsv.gz ROWS-1.tsv.gz ROWS-2.tsv.gz [--json OUT]
"""
import argparse
import csv
import gzip
import json
import math
import random
from collections import defaultdict

CHECKS = {  # site code -> export column
    'BC2': 'BID-COUNT 2', 'BV1': 'BID-VALID only one valid of 2+', 'B5': 'B5 large first gap',
    'B4': 'B4 low bid dispersion', 'B7': 'B7 same-minute bids', 'B1': 'B1 single bid', 'K5': 'K5 restricted competition',
    'B12': 'B12 win >= 1.01 points above floor', 'K7': 'K7 award 92.2-100 % of reserve, no floor', 'B8': 'B8 exact floor hit',
    'N4': 'N4 supplier dependence >= 25 %', 'G3': 'G3 buyer share >= 5 %', 'G4': 'G4 concentration',
    'C11': 'UA-C11 price increase', 'G5': 'G5 3+ changes',
}
FAMILY = {'BC2': 'competition', 'BV1': 'competition', 'B5': 'competition', 'B4': 'competition', 'B7': 'competition',
          'B1': 'competition', 'K5': 'competition', 'B12': 'price', 'K7': 'price', 'B8': 'price',
          'N4': 'concentration', 'G3': 'concentration', 'G4': 'concentration', 'C11': 'execution', 'G5': 'execution'}
# Same-family pairs the site collapses to the heaviest, then cross-family pairs it adds (reference).
SAME = [('BC2', 'BV1'), ('BC2', 'B5'), ('BV1', 'B5'), ('BC2', 'B4'), ('B5', 'B4'), ('B12', 'K7'),
        ('N4', 'G3'), ('N4', 'G4'), ('G3', 'G4'), ('C11', 'G5')]
CROSS = [('BC2', 'N4'), ('BC2', 'B12'), ('N4', 'B12'), ('B5', 'N4'), ('G3', 'B12'), ('BV1', 'N4'), ('BC2', 'G3')]
BOOT = 1000


def read(paths):
    want = set(CHECKS.values())
    rows, cols = None, {}
    for p in paths:
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            r = csv.reader(f, delimiter='\t')
            head = next(r)
            idx = {name: i for i, name in enumerate(head) if name in want}
            data = [(x[1], x[2], float(x[4] or 1), {n: x[i] for n, i in idx.items()}) for x in r]
        if rows is None:
            rows = [(b, g, w) for b, g, w, _ in data]
        for n in idx:
            cols[n] = [d[3][n] for d in data]
    return rows, cols


def tables(rows, a, b):
    """Per office: labelled weight and comparison count in each cell (both, a only, b only, neither) and in total."""
    lab, cmp_ = defaultdict(lambda: defaultdict(float)), defaultdict(lambda: defaultdict(int))
    for (buyer, group, w), x, y in zip(rows, a, b):
        if x == 'u' or y == 'u':
            continue
        cell = (x == 's', y == 's')
        if group == 'comparison':
            cmp_[buyer][cell] += 1
            cmp_[buyer]['n'] += 1
        else:
            lab[buyer][cell] += w
            lab[buyer]['n'] += w
    return {o: (lab[o], cmp_[o]) for o in lab if cmp_[o]['n']}


def lr(offices, cells):
    num = den = 0.0
    for l, c in offices:
        num += sum(l[k] for k in cells) / l['n']
        den += (sum(c[k] for k in cells) + 0.5) / (c['n'] + 1)
    return num / den if den else float('nan')


def pts(x):
    return 10 * math.log2(x) if x > 0 else float('-inf')


def measures(offices):
    both, a_any, b_any = [(True, True)], [(True, True), (True, False)], [(True, True), (False, True)]
    pa, pb, pab = pts(lr(offices, a_any)), pts(lr(offices, b_any)), pts(lr(offices, both))
    return {'A': pa, 'B': pb, 'both': pab, 'extra_over_max': pab - max(pa, pb), 'extra_over_sum': pab - (pa + pb)}


def run(rows, cols, a, b, rng):
    t = tables(rows, cols[CHECKS[a]], cols[CHECKS[b]])
    offices = list(t.values())
    n_both = sum(l[(True, True)] for l, _ in offices)
    c_both = sum(c[(True, True)] for _, c in offices)
    if not offices or not c_both:  # exclusive by definition (e.g. B5 needs 3+ bids, K7 a tender without a floor)
        return {'pair': f'{a}+{b}', 'same_family': FAMILY[a] == FAMILY[b], 'offices': len(offices), 'never_together': True}
    m = measures(offices)
    boots = []
    for _ in range(BOOT):
        s = [offices[rng.randrange(len(offices))] for _ in offices]
        boots.append(measures(s))
    ci = {k: sorted(x[k] for x in boots if math.isfinite(x[k])) for k in m}
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))] if v else float('nan')
    return {'pair': f'{a}+{b}', 'same_family': FAMILY[a] == FAMILY[b], 'offices': len(offices),
            'labelled_with_both': round(n_both, 1), **{k: round(v, 1) for k, v in m.items()},
            **{f'{k}_ci': [round(q(v, .05), 1), round(q(v, .95), 1)] for k, v in ci.items() if k.startswith('extra')}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rows', nargs='+')
    ap.add_argument('--json')
    args = ap.parse_args()
    rows, cols = read(args.rows)
    rng = random.Random(20261112)
    out = []
    print('| Pair | Same family | Offices | Labelled with both | A | B | Both | Both − heavier (90 % CI) | Both − sum (90 % CI) |')
    print('| --- | --- | --- | --- | --- | --- | --- | --- | --- |')
    for a, b in SAME + CROSS:
        r = run(rows, cols, a, b, rng)
        out.append(r)
        if r.get('never_together'):
            print(f"| {r['pair']} | {'yes' if r['same_family'] else 'no'} | {r['offices']} | never together in the data | | | | | |", flush=True)
            continue
        print(f"| {r['pair']} | {'yes' if r['same_family'] else 'no'} | {r['offices']} | {r['labelled_with_both']} | {r['A']} | {r['B']} | "
              f"{r['both']} | {r['extra_over_max']} ({r['extra_over_max_ci'][0]} to {r['extra_over_max_ci'][1]}) | "
              f"{r['extra_over_sum']} ({r['extra_over_sum_ci'][0]} to {r['extra_over_sum_ci'][1]}) |", flush=True)
    if args.json:
        with open(args.json, 'w') as f:
            json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
