#!/usr/bin/env python3
"""Research only: is Ukraine's rotation check (#57-past) more than busy buyers or frequent co-bidding?

Reads the row dump written by tools/ukraine-pattern-checks.py (PREFIX-rows-all-tenders.jsonl.gz and
PREFIX-rows-one-per-case.jsonl.gz: hashed ids, groups, buyer hash, case, checks incl. 57-past and the controls
_nbids, _buyer_past, _cobid_past). For each control, labelled awards are compared with comparisons in the same
stratum: observed labelled hits / expected hits (sum of the stratum's comparison hit rate over labelled rows), with
a case bootstrap. Strata are the control's own comparison quartiles (no fixed cut-offs); _cobid_past = 0 is its own
stratum because a rotation hit needs at least one earlier joint bid. Also: the hit rate among awards that had a
chance to rotate (_cobid_past >= 1), labelled vs comparison.

With --check cobid the hit is instead "the winner and a co-bidder bid together at this buyer in the year before"
(_cobid_past >= 1), controlled for bid count and buyer activity.

  python3 tools/ukraine-rotation-controls.py PREFIX [--check rotation|cobid] [--out FILE.json]
"""
import argparse
import gzip
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

CHECK = '57-past'


def load(path, check='rotation'):
    rows = []
    for line in gzip.open(path, 'rt'):
        r = json.loads(line)
        c = r['checks']
        if c.get(CHECK) is None or ('combined' not in r['groups'] and 'comparison' not in r['groups']):
            continue
        hit = c[CHECK] >= 1 if check == 'rotation' else (c.get('_cobid_past') or 0) >= 1
        rows.append({'lab': 'combined' in r['groups'], 'case': r['case'], 'hit': hit,
                     'nbids': c.get('_nbids'), 'buyer_past': c.get('_buyer_past'), 'cobid': c.get('_cobid_past')})
    return rows


def strata(rows, key):
    comp = np.array([r[key] for r in rows if not r['lab'] and r[key] is not None], float)
    pos = comp[comp > 0] if key == 'cobid' else comp
    cuts = np.unique(np.quantile(pos, [0.25, 0.5, 0.75])) if len(pos) else np.array([])

    def s(v):
        if v is None:
            return None
        if key == 'cobid' and v == 0:
            return 'zero'
        return int(np.searchsorted(cuts, v, side='right'))
    return s, cuts.tolist()


def controlled(rows, key):
    s, cuts = strata(rows, key)
    comp_hits, comp_n = defaultdict(int), defaultdict(int)
    for r in rows:
        if not r['lab'] and s(r[key]) is not None:
            comp_n[s(r[key])] += 1
            comp_hits[s(r[key])] += r['hit']
    rate = {k: comp_hits[k] / comp_n[k] for k in comp_n}
    labelled = [r for r in rows if r['lab'] and s(r[key]) in rate]
    by_case = defaultdict(list)
    for r in labelled:
        by_case[r['case']].append(r)

    def ratio(sample):
        obs = sum(r['hit'] for r in sample)
        exp = sum(rate[s(r[key])] for r in sample)
        return obs / exp if exp else None, obs, exp
    point, obs, exp = ratio(labelled)
    rng, cases, boots = random.Random(1115), list(by_case), []
    for _ in range(2000):
        sample = [r for c in (rng.choice(cases) for _ in cases) for r in by_case[c]]
        v = ratio(sample)[0]
        if v is not None:
            boots.append(v)
    ci = [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))] if boots else None
    return {'control': key, 'cuts': cuts, 'labelled': len(labelled), 'cases': len(cases), 'observed': obs,
            'expected': round(exp, 2), 'ratio': round(point, 3) if point else None,
            'ci95': [round(x, 3) for x in ci] if ci else None,
            'strata': {str(k): {'comparison_rate': round(rate[k], 4), 'comparisons': comp_n[k],
                                'labelled': sum(s(r[key]) == k for r in labelled),
                                'labelled_hits': sum(r['hit'] for r in labelled if s(r[key]) == k)} for k in sorted(rate, key=str)}}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('prefix')
    p.add_argument('--check', choices=('rotation', 'cobid'), default='rotation')
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    result = {}
    for variant in ('all-tenders', 'one-per-case'):
        rows = load(f'{a.prefix}-rows-{variant}.jsonl.gz', a.check)
        lab = [r for r in rows if r['lab']]
        comp = [r for r in rows if not r['lab']]
        raw = (sum(r['hit'] for r in lab) / len(lab)) / (sum(r['hit'] for r in comp) / len(comp))
        chance_l = [r for r in lab if (r['cobid'] or 0) >= 1]
        chance_c = [r for r in comp if (r['cobid'] or 0) >= 1]
        res = {'labelled': len(lab), 'comparisons': len(comp), 'raw_ratio_unweighted': round(raw, 3),
               'with_chance': {'labelled': len(chance_l), 'comparisons': len(chance_c),
                               'labelled_hit_rate': round(sum(r['hit'] for r in chance_l) / len(chance_l), 4) if chance_l else None,
                               'comparison_hit_rate': round(sum(r['hit'] for r in chance_c) / len(chance_c), 4) if chance_c else None},
               'controls': [controlled(rows, k) for k in (('nbids', 'buyer_past', 'cobid') if a.check == 'rotation'
                                                          else ('nbids', 'buyer_past'))]}
        result[variant] = res
        print(variant, json.dumps({k: v for k, v in res.items() if k != 'controls'}))
        for c in res['controls']:
            print(f"  {c['control']}: observed {c['observed']} / expected {c['expected']} = {c['ratio']} {c['ci95']} "
                  f"({c['labelled']} labelled, {c['cases']} cases; cuts {c['cuts']})")
    if a.out:
        a.out.write_text(json.dumps(result, indent=1) + '\n')


if __name__ == '__main__':
    main()
