#!/usr/bin/env python3
"""Group the DOJ release extractions (tools/extract-us-doj-rigging.py) into cases, in the case-list format of
tools/match-us-case-contracts.py, so the FPDS matcher can run on them (research/calibration/us-labels-plan.md step 2).

Only releases the reader marked relevant with federal funding and at least one company are used. Releases sharing a
normalised company name form one case (union-find). Each case row: companies, agencies, contract numbers, products,
places, conduct years (min-max over the releases), outcome, release URLs, and `overlaps` = case ids of
us-labels/sol-cases-1.tsv that share a company (the merge keeps those apart until reviewed).

Output (local cache only, it holds company names): ~/.cache/contract-signals/us-labels-doj/sol-cases-1.tsv, plus
cases/<id>/contracts.json with the companies and named contract numbers (the matcher reads both).

  python3 tools/build-us-doj-cases.py
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

CACHE = Path.home() / '.cache/contract-signals'
SRC = CACHE / 'us-labels/doj-rigging'
OUT = CACHE / 'us-labels-doj'
SUFFIX = r'\b(inc|incorporated|llc|ltd|limited|co|corp|corporation|company|lp|llp|plc|the)\b'
COLUMNS = ['case_id', 'conduct_type', 'outcome(plea|conviction|settlement|indictment|acquitted|dismissed)',
           'outcome_date', 'defendant_companies', 'federal_agency', 'sub_agency_or_office', 'contract_ids', 'place',
           'conduct_years', 'amount_usd', 'source_url', 'products', 'overlaps', 'releases']


def key(name):
    return ' '.join(re.sub(SUFFIX, ' ', re.sub(r'[^a-z0-9 ]', ' ', (name or '').lower().replace('&', ' and '))).split())


def main():
    rows = [json.loads(p.read_text()) for p in sorted(SRC.glob('*.json'))]
    rows = [r for r in rows if r.get('relevant') and r.get('funding') == 'federal' and r.get('companies')]
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    owner = {}
    for i, r in enumerate(rows):
        for c in r['companies']:
            k = key(c)
            if len(k) < 4:
                continue
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    groups = defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(rows[i])
    sol = list(csv.DictReader((CACHE / 'us-labels/sol-cases-1.tsv').open(), delimiter='\t'))
    sol_keys = {s['case_id']: {key(c) for c in s['defendant_companies'].split(';') if len(key(c)) >= 4} for s in sol}
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for n, group in enumerate(sorted(groups.values(), key=lambda g: min(r.get('release_date') or '' for r in g)), 1):
        cid = f'DOJ{n:03d}'
        companies = sorted({c for r in group for c in r['companies']})
        keys = {key(c) for c in companies}
        years = [int(y) for r in group for y in re.findall(r'(?:19|20)\d\d', str(r.get('conduct_years') or ''))]
        numbers = sorted({x for r in group for x in r.get('contract_numbers') or []})
        out.append({
            'case_id': cid,
            'conduct_type': ';'.join(sorted({c for r in group for c in r.get('conduct') or []})),
            'outcome(plea|conviction|settlement|indictment|acquitted|dismissed)':
                ';'.join(sorted({r.get('outcome') or '' for r in group})),
            'outcome_date': ';'.join(sorted({r.get('outcome_date') or '' for r in group} - {''})),
            'defendant_companies': ';'.join(companies),
            'federal_agency': ';'.join(sorted({a for r in group for a in r.get('agencies') or []})),
            'sub_agency_or_office': '',
            'contract_ids': ';'.join(numbers),
            'place': ';'.join(sorted({p for r in group for p in r.get('places') or []})),
            'conduct_years': f'{min(years)}-{max(years)}' if years else '',
            'amount_usd': ';'.join(str(r['affected_amount_usd']) for r in group if r.get('affected_amount_usd')),
            'source_url': ';'.join(r.get('url') or '' for r in group),
            'products': ' | '.join(sorted({r.get('products') or '' for r in group} - {''})),
            'overlaps': ';'.join(s for s, k in sol_keys.items() if k & keys),
            'releases': str(len(group)),
        })
        d = OUT / 'cases' / cid
        d.mkdir(parents=True, exist_ok=True)
        (d / 'contracts.json').write_text(json.dumps({
            'case_id': cid, 'companies': [{'name': c} for c in companies],
            'contracts': [{'id': x, 'agency': ''} for x in numbers]}, indent=1) + '\n')
    with (OUT / 'sol-cases-1.tsv').open('w', newline='') as f:
        w = csv.DictWriter(f, COLUMNS, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(f'{len(rows)} federal releases -> {len(out)} cases; {sum(bool(r["overlaps"]) for r in out)} overlap '
          f'sol-cases-1; {sum(bool(r["conduct_years"]) for r in out)} with conduct years')


if __name__ == '__main__':
    main()
