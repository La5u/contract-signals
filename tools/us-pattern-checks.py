#!/usr/bin/env python3
"""Research only: rate FPDS-based checks on US collusion labels (research/calibration/us-labels-plan.md step 4).

Labels: tier-B awards of tools/us-case-products.py (<labels>/matches/tier-b.tsv: a case company's awards at the case
agency in the conduct years, restricted to the case's products). Cases without conduct years are left out (their name
matches span every year). Families: `collusion` (bid rigging, cover bids, price fixing, market allocation, no
bribery) and, as a variant, `rigging incl. bribery` (all DOJ rigging cases).

Comparisons: base awards in the same awarding office (`buyer`), fiscal year and PSC 2-character group as a labelled
award, to recipients that are not a company of any case. Each office counts once per group (buyer weighting, as in
every country); cases are resampled in the bootstrap.

Measures per award, from its base transaction (modification 0) and all its transactions in the yearly databases:

- offers: number of offers received (continuous); single offer: offers == 1 among competed awards (A, D, F, CDO);
- not competed: extent competed B, C, G or NDO (vs A, D, E, F, CDO); only one source: solicitation procedure SSS;
- modifications: transactions after the base (continuous); growth: total obligated / base-and-all-options value at
  award (continuous); solicitation days: award date - solicitation date (continuous).

Continuous measures get one CV-chosen range [a, b) on comparison percentiles (tools/korea-curves.py, as the Ukraine
pattern checks); binary ones the decision rule. Frozen holdout: case-hash fold 0 for labels, office-hash fold 0 for
comparisons (as Korea): ranges are chosen on folds 1-4 and then rated on fold 0 alone.

Writes <labels>/us-cohort.jsonl.gz (award key, office, group, measures; no names; local) and the aggregate
reports research/calibration/us-pattern-checks-results.{json,md}.

  python3 tools/us-pattern-checks.py --labels ~/.cache/contract-signals/us-labels-doj [--rate-only]
"""
import argparse
import csv
import gzip
import json
import math
import sqlite3
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path.home() / '.cache/contract-signals'
curves = load('us_pattern_curves', 'tools/korea-curves.py')
matcher = load('us_matcher', 'tools/match-us-case-contracts.py')
pp, lc = curves.pp, curves.lc
CHECKS = {'offers': 'Offers received (count)', 'single-offer': 'Single offer, competed award',
          'not-competed': 'Not competed (extent competed B/C/G/NDO)', 'one-source': 'Only one source (SSS)',
          'mods': 'Modifications after award (count)', 'growth': 'Total obligated / options value at award (ratio)',
          'sol-days': 'Solicitation to award (days)'}
BINARY = {'single-offer', 'not-competed', 'one-source'}
COLLUSION = {'bid_rigging', 'cover_bids', 'price_fixing', 'market_allocation'}
COMPETED, NOT_COMPETED = {'A', 'D', 'F', 'CDO'}, {'B', 'C', 'G', 'NDO'}
BASE = ('SELECT contract_award_unique_key, awarding_office_code, awarding_sub_agency_code, product_or_service_code, '
        'recipient_name, recipient_parent_name, number_of_offers_received, extent_competed_code, '
        'solicitation_procedures_code, solicitation_date, action_date, base_and_all_options_value FROM tx '
        "WHERE modification_number = '0'")


def fiscal_year(day):
    return int(day[:4]) + (int(day[5:7]) >= 10)


def days(a, b):
    try:
        return (date.fromisoformat(a[:10]) - date.fromisoformat(b[:10])).days
    except (TypeError, ValueError):
        return None


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_labels(base):
    cases = {r['case_id']: r for r in csv.DictReader((base / 'sol-cases-1.tsv').open(), delimiter='\t')}
    labels = {}
    for r in csv.DictReader((base / 'matches/tier-b.tsv').open(), delimiter='\t'):
        c = cases[r['case_id']]
        if not c['conduct_years']:
            continue
        conduct = set(c['conduct_type'].split(';'))
        if not conduct & COLLUSION:
            continue
        outcome = set(c['outcome(plea|conviction|settlement|indictment|acquitted|dismissed)'].split(';'))
        labels.setdefault(r['contract_award_unique_key'], {
            'case': r['case_id'], 'bribery': 'bribery' in conduct, 'indictment_only': outcome <= {'indictment', ''},
            'fy': fiscal_year(r['first_action'])})
    return labels


def build(a):
    labels = load_labels(a.labels)
    names = set()
    for base in (a.labels, CACHE / 'us-labels'):
        if (base / 'sol-cases-1.tsv').exists():
            names |= {n for c in matcher.load_cases(base).values() for n in c['names']}
    strata = defaultdict(set)  # fy -> {(office, psc2)}, filled from the labels' base rows
    rows = {}
    dbs = {int(p.stem[2:]): p for p in sorted(a.db.glob('fy*.sqlite'))}
    by_fy = defaultdict(set)
    for key, l in labels.items():
        by_fy[l['fy']].add(key)
    for fy, keys in sorted(by_fy.items()):
        if fy not in dbs:
            continue
        db = sqlite3.connect(f'file:{dbs[fy]}?mode=ro', uri=True)
        for key in keys:
            r = db.execute(BASE + ' AND contract_award_unique_key = ? LIMIT 1', (key,)).fetchone()
            if r and r[3]:
                office = r[1] or r[2]
                strata[fy].add((office, r[3][:2]))
                rows[key] = {'row': r, 'fy': fy, 'label': labels[key]}
    print(f'{len(rows)} of {len(labels)} labelled awards have a base transaction; '
          f'{sum(len(s) for s in strata.values())} office x year x PSC strata', flush=True)
    for fy, s in sorted(strata.items()):
        db = sqlite3.connect(f'file:{dbs[fy]}?mode=ro', uri=True)
        n = 0
        for r in db.execute(BASE):
            office = r[1] or r[2]
            if r[0] in rows or not r[3] or (office, r[3][:2]) not in s:
                continue
            if matcher.norm_name(r[4]) in names or matcher.norm_name(r[5]) in names:
                continue
            rows[r[0]] = {'row': r, 'fy': fy, 'label': None}
            n += 1
        print(f'fy{fy}: {n} comparison awards', flush=True)
    agg = defaultdict(lambda: [0, 0.0])
    for fy, path in sorted(dbs.items()):
        db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
        db.execute('CREATE TEMP TABLE k (v TEXT PRIMARY KEY)')
        db.executemany('INSERT INTO temp.k VALUES (?)', [(k,) for k, v in rows.items() if v['fy'] <= fy])
        for key, n, total in db.execute('SELECT contract_award_unique_key, count(*), sum(federal_action_obligation) '
                                        'FROM tx WHERE contract_award_unique_key IN temp.k GROUP BY 1'):
            agg[key][0] += n
            agg[key][1] += total or 0.0
        print(f'fy{fy}: transactions summed', flush=True)
    out = a.labels / 'us-cohort.jsonl.gz'
    with gzip.open(out, 'wt') as f:
        for key, v in rows.items():
            (_, office, sub, psc, _, _, offers, extent, procedure, sol, action, options) = v['row']
            offers, options = number(offers), number(options)
            n, total = agg[key]
            f.write(json.dumps({
                'key': key, 'office': office or sub, 'fy': v['fy'], 'psc2': psc[:2], 'label': v['label'],
                'offers': offers, 'extent': extent, 'procedure': procedure,
                'mods': max(n - 1, 0) if n else None,
                'growth': total / options if options and options > 0 else None,
                'sol_days': (lambda d: d if d is not None and d >= 0 else None)(days(action, sol)),
                'amount': total}) + '\n')
    print(f'wrote {out}', flush=True)


def measures(r):
    competed = r['extent'] in COMPETED
    return {
        'offers': r['offers'],
        'single-offer': lc.status(None if not competed or r['offers'] is None else r['offers'] == 1),
        'not-competed': lc.status(True if r['extent'] in NOT_COMPETED else False if competed or r['extent'] == 'E' else None),
        'one-source': lc.status(None if not r['procedure'] else r['procedure'] == 'SSS'),
        'mods': r['mods'], 'growth': r['growth'], 'sol-days': r['sol_days'], '_amount': r['amount']}


def rate_family(cohort, keep_label, holdout):
    rows = []
    for r in cohort:
        l = r['label']
        if l is not None and not keep_label(l):
            continue
        group = curves.fold_of(l['case']) if l else curves.fold_of(r['office'])
        if (group == 0) != holdout:
            continue
        rows.append({'id': r['key'], 'buyer': r['office'], 'case': l['case'] if l else None,
                     'groups': {'combined'} if l else {'comparison'}, 'weight': 1.0, 'checks': measures(r)})
    return rows


def rate(design, confirm):
    results = []
    for key, name in CHECKS.items():
        res = {'check': key, 'name': name}
        if key in BINARY:
            res['design'] = pp.analyse(design, key)
            res['design']['decision'] = pp.decide(res['design'])
            res['holdout'] = pp.analyse(confirm, key)
            results.append(res)
            continue
        d = curves.Data(design, key)
        res.update(labelled_known=int(d.lab.sum()), comparison_known=int((~d.lab).sum()), cases=d.nc)
        if not d.lab.any() or not (~d.lab).any():
            res['skip'] = 'no known values in both groups'
            results.append(res)
            continue
        pct = np.unique(np.quantile(d.comp_x, np.arange(1, 100) / 100))
        cell, ncell = d.cells(pct), len(pct) + 1
        with np.errstate(divide='ignore', invalid='ignore'):
            matrix, folds = curves.cv_range(d, cell, ncell)
            if sum(f is not None for f in folds) < 2 or not np.isfinite(matrix).any():
                res['skip'] = 'fewer than two scorable folds'
                results.append(res)
                continue
            i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
            choices = [curves.best_range(d, cell, ncell, mask=d.fold != k) for k in range(curves.FOLDS)]
            gains = np.array([np.log(2) - f[x, y] for f, (x, y) in zip(folds, choices) if f is not None])
            mean, se = float(gains.mean()), float(gains.std(ddof=1) / np.sqrt(len(gains)))
        lo = -math.inf if i == 0 else float(pct[i - 1])
        hi = math.inf if j == ncell else float(pct[j - 1])
        accepted = bool(np.isfinite(mean) and np.isfinite(se) and mean > se)
        res.update(range=[None if math.isinf(lo) else lo, None if math.isinf(hi) else hi], cv_accepted=accepted,
                   cv_gain=mean, cv_gain_se=se, scorable_folds=len(gains))
        res['design'] = curves.rated(design, key, [('chosen', lo, hi)])[0]
        if not accepted:
            res['design']['decision'] = 'CV rejected; no points'
        res['holdout'] = curves.rated(confirm, key, [('chosen', lo, hi)])[0] if confirm else None
        results.append(res)
    return results


def fmt(x):
    if not x or not x.get('combined') or x['combined']['rate'] is None:
        return 'NA', 'NA', 'NA'
    c, k = x['combined'], x['comparison']
    rate = lambda g: f"{g['rate'] * 100:.1f}% ({g['tender_hits']}/{g['tenders']}, {g['buyers']} offices)" if g['rate'] is not None else 'NA'
    ci = f" [{x['lr_ci'][0]}, {x['lr_ci'][1]}]" if x.get('lr_ci') else ''
    return rate(c), rate(k), f"{x.get('lr_shrunk')}{ci}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--labels', type=Path, required=True)
    p.add_argument('--db', type=Path, default=CACHE / 'us-fpds/db')
    p.add_argument('--rate-only', action='store_true')
    p.add_argument('--out', type=Path, default=ROOT / 'research/calibration/us-pattern-checks-results')
    a = p.parse_args()
    if not a.rate_only:
        build(a)
    cohort = [json.loads(line) for line in gzip.open(a.labels / 'us-cohort.jsonl.gz', 'rt')]
    families = {'collusion': lambda l: not l['bribery'],
                'collusion, no indictment-only cases': lambda l: not l['bribery'] and not l['indictment_only'],
                'rigging incl. bribery': lambda l: True}
    report = {}
    lines = ['# US pattern checks: results (research only)', '',
             'Tool: tools/us-pattern-checks.py. Labels: DOJ rigging cases, tier B (case company at case agency, conduct',
             'years, case products; tools/us-case-products.py). Comparisons: other vendors\' base awards, same office,',
             'fiscal year and PSC group. Ranges chosen on folds 1-4; "Holdout" rates the same range on frozen fold 0.', '']
    for fam, keep in families.items():
        design, confirm = rate_family(cohort, keep, False), rate_family(cohort, keep, True)
        nlab = sum('combined' in r['groups'] for r in design)
        ncase = len({r['case'] for r in design if r['case']})
        print(f'{fam}: design {nlab} labelled ({ncase} cases), {len(design) - nlab} comparisons; '
              f'holdout {sum("combined" in r["groups"] for r in confirm)} labelled', flush=True)
        results = rate(design, confirm)
        report[fam] = {'design_labelled': nlab, 'design_cases': ncase, 'design_comparisons': len(design) - nlab,
                       'holdout_labelled': sum('combined' in r['groups'] for r in confirm),
                       'holdout_cases': len({r['case'] for r in confirm if r['case']}), 'results': results}
        lines += [f'## {fam}', '', f"Design: {nlab} labelled awards ({ncase} cases), {len(design) - nlab} comparisons. "
                  f"Holdout: {report[fam]['holdout_labelled']} labelled ({report[fam]['holdout_cases']} cases).", '',
                  '| Check | Range | CV | Labelled hit | Comparison hit | LR [95 %] | Decision | Holdout LR |',
                  '|---|---|---|---|---|---|---|---|']
        for r in results:
            if r.get('skip'):
                lines.append(f"| {r['check']} {r['name']} | | | | | | {r['skip']} | |")
                continue
            lab, comp, lr = fmt(r['design'])
            rng = f"[{r['range'][0]}, {r['range'][1]})" if r.get('range') else 'yes/no'
            cv = '' if r['check'] in BINARY else ('yes' if r['cv_accepted'] else 'no')
            hold = fmt(r.get('holdout'))[2]
            lines.append(f"| {r['check']} {r['name']} | {rng} | {cv} | {lab} | {comp} | {lr} | "
                         f"{r['design'].get('decision')} | {hold} |")
        lines.append('')
    a.out.with_suffix('.json').write_text(json.dumps(report, indent=1, default=str) + '\n')
    a.out.with_suffix('.md').write_text('\n'.join(lines) + '\n')
    print(f'wrote {a.out}.md/.json', flush=True)


if __name__ == '__main__':
    main()
