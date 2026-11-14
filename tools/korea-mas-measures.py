#!/usr/bin/env python3
"""Research only, offline: MAS-PRICE and MAS-STEER, fixed in korea-labels-plan.md on 2026-11-10.

Universe: Data Hub UI-ADOXFA-190R item lines (datahub-items/<class>/<year>.csv.gz, tools/fetch-korea-datahub-items.py)
that are delivery requests (계약납품구분 납품), MAS (MAS여부 Y), second-stage (이단계경쟁제안서제출여부 Y), original
version (변경차수 00); a line listed under two classes counts once. Labels: KFTC bid rigging linked by amount
(ftc/extract/mas-links.jsonl, tools/match-korea-kftc-mas.py); case = KFTC case number; buyer = 수요기관코드.

  MAS-PRICE  per line: unit price / median unit price of the same product (물품식별번호) over the other second-stage
             requests of the same calendar year (at least 3 others, else unknown); per request the supply-amount
             weighted mean of its known lines
  MAS-STEER  the supplier's share of the buyer's second-stage supply amount in the same 8-digit class and year, this
             request left out; unknown when the buyer has no other request there (class = the request's largest)

Rated with tools/korea-curves.py (one CV-chosen range, nested gate, buyer resampling, value-band control deciding),
on all labelled requests and one per case.

  python3 -I tools/korea-mas-measures.py --json OUT.json
"""
import argparse
import bisect
import csv
import gzip
import importlib.util
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASE = Path.home() / '.cache/contract-signals/korea'
MEASURES = ('MAS-PRICE', 'MAS-STEER')


def num(s):
    s = re.sub(r'[^\d.-]', '', s or '')
    try:
        return float(s)
    except ValueError:
        return None


def load_lines(folder):
    lines, seen = [], set()
    for f in sorted(folder.glob('*/*.csv.gz')):
        with gzip.open(f, 'rt', encoding='utf-8', newline='') as fh:
            for r in csv.DictReader(fh, delimiter='\t'):
                if (r['계약납품구분'] != '납품' or r['변경차수'] != '00' or r['MAS여부'] != 'Y'
                        or r['이단계경쟁제안서제출여부'] != 'Y'):
                    continue
                key = (r['계약(납품요구)번호'], r['물품순번'])
                if key in seen:
                    continue
                seen.add(key)
                date = r['최초계약(납품요구)일자'] or r['계약(납품요구)일자']
                lines.append({'no': key[0], 'year': date[:4], 'buyer': r['수요기관코드'], 'supplier': r['사업자등록번호'],
                              'class': r['물품분류번호'], 'product': r['물품식별번호'], 'price': num(r['계약납품단가']),
                              'amount': num(r['공급금액']) or 0.0})
    return lines


def measures(lines):
    reqs = {}
    for ln in lines:
        q = reqs.setdefault(ln['no'], {'year': ln['year'], 'buyer': ln['buyer'], 'supplier': ln['supplier'],
                                       'amount': 0.0, 'by_class': Counter(), 'lines': []})
        q['amount'] += ln['amount']
        q['by_class'][ln['class']] += ln['amount']
        q['lines'].append(ln)
    # MAS-PRICE: per product and year, unit prices by request (one median price per request, so a request with
    # several lines of one product counts once among the "others").
    prices = defaultdict(lambda: defaultdict(list))
    for ln in lines:
        if ln['price'] and ln['product']:
            prices[ln['product'], ln['year']][ln['no']].append(ln['price'])
    # Each request's median once, sorted per product and year; the median of the others is then read off by position
    # (was recomputed for every line, quadratic in a product's requests). Same values, same arithmetic as
    # statistics.median on the others: the middle one, or the mean of the two middle ones.
    own, ranked = {}, {}
    for key, by_req in prices.items():
        own[key] = {k: statistics.median(v) for k, v in by_req.items()}
        ranked[key] = sorted(own[key].values())

    def median_of_others(key, no):
        srt = ranked[key]
        cut = bisect.bisect_left(srt, own[key][no])
        n = len(srt) - 1
        at = lambda j: srt[j] if j < cut else srt[j + 1]
        return at(n // 2) if n % 2 else (at(n // 2 - 1) + at(n // 2)) / 2

    for no, q in reqs.items():
        num_, den = 0.0, 0.0
        for ln in q['lines']:
            if not ln['price'] or not ln['product'] or ln['amount'] <= 0:
                continue
            key = ln['product'], q['year']
            if len(ranked[key]) - 1 < 3:
                continue
            num_ += ln['amount'] * ln['price'] / median_of_others(key, no)
            den += ln['amount']
        q['MAS-PRICE'] = num_ / den if den else None
    # MAS-STEER: the buyer's second-stage amount per class and year, by supplier.
    market = defaultdict(Counter)
    for q in reqs.values():
        for c, a in q['by_class'].items():
            market[q['buyer'], c, q['year']][q['supplier']] += a
    for q in reqs.values():
        c = q['by_class'].most_common(1)[0][0]
        m = market[q['buyer'], c, q['year']]
        total = sum(m.values()) - q['by_class'][c]
        q['MAS-STEER'] = (m[q['supplier']] - q['by_class'][c]) / total if total > 0 else None
    return reqs


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--items', type=Path, default=BASE / 'datahub-items')
    p.add_argument('--links', type=Path, default=BASE / 'ftc/extract/mas-links.jsonl')
    p.add_argument('--json', type=Path, required=True)
    args = p.parse_args()
    reqs = measures(load_lines(args.items))
    case_of = {}
    for x in map(json.loads, open(args.links)):
        if x['link'] == 'amount':
            case_of[x['candidates'][0]['number']] = x['case_no'] or x['serial']
    missing = [n for n in case_of if n not in reqs]
    print(f'{len(reqs)} second-stage requests; {len(case_of)} labelled, {len(missing)} not in the universe')
    rows = []
    for no, q in reqs.items():
        lab = no in case_of
        rows.append({'groups': {'combined', 'collusion'} if lab else {'comparison'}, 'buyer': q['buyer'], 'weight': 1.0,
                     'case': case_of[no] if lab else None, 'key': no,
                     'checks': {'MAS-PRICE': q['MAS-PRICE'], 'MAS-STEER': q['MAS-STEER'], '_amount': q['amount'], '_bids': None}})
    for m in MEASURES:
        known = [r for r in rows if r['checks'][m] is not None]
        for g in ('combined', 'comparison'):
            v = sorted(r['checks'][m] for r in known if g in r['groups'])
            if v:
                print(f'{m} {g}: {len(v)} known, median {v[len(v) // 2]:.3f}, '
                      f'quartiles {v[len(v) // 4]:.3f}–{v[3 * len(v) // 4]:.3f}')
    spec = importlib.util.spec_from_file_location('cv', ROOT / 'tools/korea-curves.py')
    cv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cv)
    one = {}
    for r in sorted(rows, key=lambda r: (-r['checks']['_amount'], r['key'])):   # largest request per case
        if r['case'] is not None:
            one.setdefault(r['case'], r)
    sets = {'all labelled requests (decision basis)': rows,
            'one per case (robustness)': [r for r in rows if r['case'] is None] + list(one.values())}
    out = {'requests': len(reqs), 'labelled': len(case_of) - len(missing), 'measures': {}}
    for name, rs in sets.items():
        for m in MEASURES:
            print(f'\n## {m}: {name}\n', flush=True)
            res = cv.curve(rs, m)
            if 'range' in res:
                res['points'] = res['range']['value_controlled']['points'] if res['range']['accepted'] and res['range'].get('value_controlled') else 0.0
                print(f'Deciding basis value_controlled: {res["points"]:g} points')
            out['measures'].setdefault(m, {})[name] = res
    args.json.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + '\n')


if __name__ == '__main__':
    main()
