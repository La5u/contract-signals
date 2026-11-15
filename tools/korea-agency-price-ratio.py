#!/usr/bin/env python3
"""Research only: the price-ratio check (award / planned price, Korea K6 / PRICE-RATIO) on KFTC-rigged tenders outside
KONEPS: defence (DAPA, D2B) contracts and KOGAS bids, linked by tools/match-korea-kftc-agencies.py.

An out-of-sample test of Korea's strongest check on other procurement systems. Labels: agency-links.jsonl rows with
source dapa or kogas and a unique link; the linked record's published winning rate (DAPA cntrctBidnRate, KOGAS
SUCCESS_RATE, % of the planned price). Comparisons: the same agency's other competitive records (method not 수의계약)
with a rate in (0, 120] % (DAPA: published rate, else award / planned amount; KOGAS fractions scaled to %), same business type and calendar year as some label. Buyer weighting: DAPA by ordering unit
(ornt), KOGAS by business type x year (it publishes no ordering unit). One CV-chosen range [a, b) on the comparison
percentiles (tools/korea-curves.py), chosen on case folds 1-4 and rated unchanged on the frozen fold 0 (labels by
case hash, comparisons by buyer hash). Weight 1 per label (KFTC pending-challenge weighting not applied here).

  python3 tools/korea-agency-price-ratio.py [--out research/calibration/korea-agency-price-ratio.json]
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

ROOT = Path(__file__).resolve().parents[1]
K = Path.home() / '.cache/contract-signals/korea'
curves = load('agency_curves', 'tools/korea-curves.py')
lc = curves.lc
NAME = 'award / planned price (%)'


def rate(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if 0 < x <= 120 else None


def dapa_rate(r):
    """Published winning rate; else award / planned amount (domestic goods publish no rate). Unit-price contracts,
    whose planned amount is a unit price, fall outside (0, 120] and stay unknown."""
    x = rate(r.get('cntrctBidnRate'))
    if x is not None:
        return x
    try:
        planned, amount = float(r.get('cntrctPlanaAmnt') or 0), float(r.get('cntrctAmnt') or 0)
    except ValueError:
        return None
    return rate(100 * amount / planned) if planned > 0 and amount > 0 else None


def kogas_rate(v):
    """KOGAS publishes the rate as a fraction (0.888) in most rows; as % where above 1.5."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return rate(x * 100 if x <= 1.5 else x)


def records():
    """id -> (agency, buyer key, type, year, method, rate, amount)."""
    out = {}
    for kind in ('domestic', 'facility'):
        for path in sorted((K / 'dapa/contracts' / kind).glob('*.jsonl.gz')):
            for line in gzip.open(path, 'rt'):
                r = json.loads(line)
                out[f"dapa:{kind}:{r.get('cntrctNo')}"] = ('dapa', 'dapa:' + (r.get('ornt') or '?'), r.get('cntrctDivs'),
                                                          str(r.get('cntrctDate') or '')[:4], r.get('cntrctMth'),
                                                          dapa_rate(r), float(r.get('cntrctAmnt') or 0))
    for path in sorted((K / 'agencies/kogas').glob('*.jsonl.gz')):
        for line in gzip.open(path, 'rt'):
            r = json.loads(line)
            year = str(r.get('SUCCESS_DT') or r.get('OPEN_DT') or '')[:4]
            out[f"kogas:{r.get('NOTICE_CODE')}"] = ('kogas', f"kogas:{r.get('WORK_TYPE_NAME')}:{year}",
                                                    r.get('WORK_TYPE_NAME'), year, r.get('CONT_METHOD_NAME'),
                                                    kogas_rate(r.get('SUCCESS_RATE')), float(r.get('SUCCESS_AMT') or 0))
    return out


def label_ids(rec):
    labels = {}
    for line in open(K / 'ftc/extract/agency-links.jsonl'):
        r = json.loads(line)
        if r.get('source') not in ('dapa', 'kogas') or r['link'] in ('unmatched', 'ambiguous') or len(r['candidates']) != 1:
            continue
        c = r['candidates'][0]
        rid = c['contracts'][0] if c.get('contracts') else c['notice_no'].replace('notice:', '')
        if r['source'] == 'kogas' and not rid.startswith('kogas:'):
            rid = 'kogas:' + rid.split(':')[-1]
        if rid in rec:
            labels.setdefault(rid, r.get('case_no') or r['serial'])
    return labels


def rows_for(rec, labels, holdout):
    strata = {(rec[i][0], rec[i][2], rec[i][3]) for i in labels}
    rows = []
    for rid, (agency, buyer, kind, year, method, x, amount) in rec.items():
        lab = labels.get(rid)
        if lab is None and (method == '수의계약' or (agency, kind, year) not in strata):
            continue
        fold = curves.fold_of(lab) if lab else curves.fold_of(buyer)
        if (fold == 0) != holdout:
            continue
        rows.append({'id': rid, 'buyer': buyer, 'case': lab, 'groups': {'combined'} if lab else {'comparison'},
                     'weight': 1.0, 'checks': {NAME: x, '_amount': amount}})
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--out', type=Path, default=ROOT / 'research/calibration/korea-agency-price-ratio.json')
    a = p.parse_args()
    rec = records()
    labels = label_ids(rec)
    known = {i: c for i, c in labels.items() if rec[i][5] is not None}
    print(f'{len(rec)} agency records; {len(labels)} labelled ({len(set(labels.values()))} cases), '
          f'{len(known)} with a rate', flush=True)
    result = {'labelled': len(labels), 'labelled_with_rate': len(known), 'cases': len(set(known.values())),
              'by_agency': {g: sum(rec[i][0] == g for i in known) for g in ('dapa', 'kogas')}}
    for scope, keep in (('both', lambda g: True), ('dapa', lambda g: g == 'dapa'), ('kogas', lambda g: g == 'kogas')):
        sub = {i: c for i, c in known.items() if keep(rec[i][0])}
        srec = {i: v for i, v in rec.items() if keep(v[0])}
        design, confirm = rows_for(srec, sub, False), rows_for(srec, sub, True)
        d = curves.Data(design, NAME)
        res = {'design_labelled': int(d.lab.sum()), 'design_cases': d.nc, 'design_comparisons': int((~d.lab).sum()),
               'holdout_labelled': sum(r['case'] is not None and r['checks'][NAME] is not None for r in confirm)}
        if d.lab.sum() and (~d.lab).sum():
            pct = np.unique(np.quantile(d.comp_x, np.arange(1, 100) / 100))
            cell, ncell = d.cells(pct), len(pct) + 1
            with np.errstate(divide='ignore', invalid='ignore'):
                matrix, folds = curves.cv_range(d, cell, ncell)
                if sum(f is not None for f in folds) >= 2 and np.isfinite(matrix).any():
                    i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
                    choices = [curves.best_range(d, cell, ncell, mask=d.fold != k) for k in range(curves.FOLDS)]
                    gains = np.array([np.log(2) - f[x, y] for f, (x, y) in zip(folds, choices) if f is not None])
                    lo = -math.inf if i == 0 else float(pct[i - 1])
                    hi = math.inf if j == ncell else float(pct[j - 1])
                    mean, se = float(gains.mean()), float(gains.std(ddof=1) / np.sqrt(len(gains)))
                    res.update(range=[lo, hi], cv_gain=mean, cv_se=se, cv_accepted=bool(mean > se),
                               design=curves.rated(design, NAME, [('chosen', lo, hi)])[0],
                               holdout=curves.rated(confirm, NAME, [('chosen', lo, hi)])[0] if res['holdout_labelled'] else None,
                               k6_design=curves.rated(design, NAME, [('>= 95 (K6 reference)', 95, math.inf)])[0])
                else:
                    res['skip'] = 'fewer than two scorable folds'
        res['label_median'] = float(np.median(d.x[d.lab])) if d.lab.any() else None
        res['comparison_median'] = float(np.median(d.comp_x)) if (~d.lab).any() else None
        result[scope] = res
        lr = lambda x: f"{x.get('lr_shrunk')} {x.get('lr_ci')}" if x else 'NA'
        print(f"{scope}: design {res['design_labelled']} labelled ({res['design_cases']} cases) vs "
              f"{res['design_comparisons']}; medians {res['label_median']} / {res['comparison_median']}; "
              f"range {res.get('range')} CV {res.get('cv_accepted')}; LR {lr(res.get('design'))}; "
              f"holdout {res['holdout_labelled']} LR {lr(res.get('holdout'))}; K6>=95 LR {lr(res.get('k6_design'))}",
              flush=True)
    a.out.write_text(json.dumps(result, indent=1, default=str) + '\n')


if __name__ == '__main__':
    main()
