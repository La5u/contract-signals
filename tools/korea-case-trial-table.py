#!/usr/bin/env python3
"""Research only: before/after table of the 2026-11-08 case-resampling trial (tools/runs/korea-case-resample-*.sh).

Before = bootstraps by buyer, after = labels redrawn by case (CASE_RESAMPLE=1). Reads the JSON outputs, prints markdown.
Usage: python3 -I tools/korea-case-trial-table.py [DIR]
"""
import json
import sys
from pathlib import Path

DIR = Path(sys.argv[1] if len(sys.argv) > 1 else '/mnt/data/contract-signals/korea/case-trial')
BASIS = 'weighted, all linked tenders, all contracts (decision basis)'
VTP = 'value x type x period'
TWO = 'two bids x value x type x period'
STATE = 'competition state (BC2 x B5) x value x type x period'
# code, site points today, source: controls model or None for the size basis, key in that file
SITE = [('BC2 exactly two bids', 11.7, VTP, 'UA-C1 exactly two bids'),
        ('BV1 one valid bid of several', 8.6, VTP, 'BID-VALID only one valid of 2+'),
        ('B5 large first gap', 6.6, VTP, 'B5 large first gap'),
        ('B12 win above the floor', 6.6, STATE, 'B12 win >= 1.01 points above floor'),
        ('K7 award near reserve', 3.0, STATE, 'K7 award 92.2-100 % of reserve, no floor'),
        ('B8 exact floor hit', 0.0, STATE, 'B8 exact floor hit'),
        ('G3 buyer share', 7.0, None, 'G3 buyer share >= 5 %'),
        ('G4 concentration', 11.4, None, 'G4 concentration'),
        ('N4 supplier dependence', 10.3, None, 'N4 supplier dependence >= 25 %'),
        ('K5 restricted competition', 0.0, TWO, 'K5 restricted competition'),
        ('B4 low bid dispersion', 0.0, TWO, 'B4 low bid dispersion'),
        ('B7 same-minute bids', 0.0, TWO, 'B7 same-minute bids')]


def load(name):
    p = DIR / f'{name}.json'
    return json.loads(p.read_text()) if p.exists() and p.stat().st_size else None


def fmt(v):
    return '—' if v is None else f'{v:.1f}'


def control(fam, mode, model, key):
    if model is None:
        d = load(f'size-{fam}-{mode}')
        return d and ((d['checks'].get(key) or {}).get('size_standardised_inflation') or {}).get('decision_points')
    d = load(f'controls-{fam}-{mode}')
    return d and (d['models'][model].get(key) or {}).get('points')


def site():
    print('## Site checks: rigging and court labels pooled (the points on the site)\n')
    print('| Check | On the site | Rerun, by buyer | By case | Change |\n|---|---|---|---|---|')
    for name, now, model, key in SITE:
        a, b = control('both', 'buyer', model, key), control('both', 'case', model, key)
        print(f'| {name} | {fmt(now)} | {fmt(a)} | {fmt(b)} | {fmt(b - a) if a is not None and b is not None else "—"} |')
    print()


def controls_by_family():
    print('## The same site checks, each label family alone (controls only; G3, G4, N4 were run pooled)\n')
    print('| Check | Rigging, by buyer | by case | Corruption, by buyer | by case |\n|---|---|---|---|---|')
    for name, _, model, key in SITE:
        if model:
            print(f"| {name} | {fmt(control('collusion', 'buyer', model, key))} | {fmt(control('collusion', 'case', model, key))} "
                  f"| {fmt(control('corruption', 'buyer', model, key))} | {fmt(control('corruption', 'case', model, key))} |")
    print()


def ranges():
    print('## Range checks, value-controlled (research)\n')
    print('| Measure | Family | By buyer | By case |\n|---|---|---|---|')
    for fam in ('collusion', 'corruption'):
        a, b = load(f'ranges-{fam}-buyer'), load(f'ranges-{fam}-case')
        for m in (a or {}).get('measures', {}):
            get = lambda d: next(((v.get('range') or {}).get('value_controlled') or {} for k, v in d['measures'][m].items()
                                  if 'decision basis' in k), {}).get('points')
            print(f'| {m} | {fam} | {fmt(get(a))} | {fmt(get(b))} |')
    print()


def new_measures():
    print('## New measures, not on the site (only those with points either way)\n')
    print('| Measure | Labels | By buyer | By case |\n|---|---|---|---|')
    n = z = 0
    for s in ('E', 'V', 'L', 'SPEC'):
        for fam, label in (('collusion', 'rigging'), ('court', 'court'), ('audit', 'audit')):
            a, b = json.loads((DIR.parent / f'{s.lower()}-{fam}.json').read_text()), load(f'{s}-{fam}')
            for m, sets in a['measures'].items():
                p, q = sets.get(BASIS, {}).get('points'), b['measures'][m].get(BASIS, {}).get('points')
                n += 1
                if p or q:
                    print(f'| {m} | {label} | {fmt(p)} | {fmt(q)} |')
                else:
                    z += 1
    print(f'\n{z} of {n} measure-label pairs have no points either way.\n')


site()
controls_by_family()
ranges()
new_measures()
