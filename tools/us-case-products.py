#!/usr/bin/env python3
"""Product restriction for US tier-B labels (research/calibration/us-labels-plan.md step 3).

A name match (case company, case agency, conduct years; tools/match-us-case-contracts.py) is a label only for the
products the case is about. For every case with name matches this tool looks up each matched award's product or
service code (PSC, from its base transaction in the FPDS yearly databases), then asks a public-text model (DeepSeek
through ~/.local/bin/mistral) which of the case's PSC codes fit the products named in the case documents. Sent to the
model: the case's product text (from public DOJ releases) and the PSC codes with their official descriptions and award
counts; no company or person names.

Output in <labels>/matches/: `case-psc.json` (per case: product text, PSC counts, codes chosen, model reason) and
`tier-b.tsv` (name matches whose PSC was chosen, with the PSC added). Local cache only.

  python3 tools/us-case-products.py --labels ~/.cache/contract-signals/us-labels-doj [--model M]
"""
import argparse
import csv
import json
import sqlite3
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

CACHE = Path.home() / '.cache/contract-signals'
MISTRAL = Path.home() / '.local/bin/mistral'
SYSTEM = """You get the products or services a U.S. bid-rigging / procurement-fraud case was about (from the
Department of Justice release) and the federal product/service codes (PSC) of awards to the case companies at the
case agency in the conduct years. Choose the PSC codes whose description fits the products or services of the case;
leave out unrelated codes (other things the same companies sold). If the product text is too vague to decide, choose
none. Answer with JSON only: {"codes": ["<PSC>", ...], "reason": "<one sentence>"}"""


def fiscal_year(day):
    y, m = int(day[:4]), int(day[5:7])
    return y + 1 if m >= 10 else y


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--labels', type=Path, required=True)
    p.add_argument('--db', type=Path, default=CACHE / 'us-fpds/db')
    p.add_argument('--model', default='deepseek-v4-1-flash-1017')
    a = p.parse_args()
    cases = {r['case_id']: r for r in csv.DictReader((a.labels / 'sol-cases-1.tsv').open(), delimiter='\t')}
    matches = list(csv.DictReader((a.labels / 'matches/name-matches.tsv').open(), delimiter='\t'))
    by_fy = defaultdict(set)
    for m in matches:
        if m.get('first_action'):
            by_fy[fiscal_year(m['first_action'])].add(m['contract_award_unique_key'])
    psc, names = {}, {}
    for fy, keys in sorted(by_fy.items()):
        path = a.db / f'fy{fy}.sqlite'
        if not path.exists():
            continue
        db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
        for key in keys:
            row = db.execute("SELECT product_or_service_code FROM tx WHERE contract_award_unique_key = ? "
                             "ORDER BY modification_number = '0' DESC LIMIT 1", (key,)).fetchone()
            if row and row[0]:
                psc[key] = row[0]
        for code, desc in db.execute("SELECT code, description FROM codes WHERE field = 'product_or_service_code'"):
            names.setdefault(code, desc)
        print(f'fy{fy}: {len(keys)} awards looked up', flush=True)
    per_case = defaultdict(Counter)
    for m in matches:
        if m['contract_award_unique_key'] in psc:
            per_case[m['case_id']][psc[m['contract_award_unique_key']]] += 1
    out_path = a.labels / 'matches/case-psc.json'
    done = json.loads(out_path.read_text()) if out_path.exists() else {}
    for cid, counts in sorted(per_case.items()):
        if cid in done:
            continue
        products = cases[cid].get('products') or cases[cid].get('conduct_type') or ''
        listing = '\n'.join(f'{code}: {names.get(code, "?")} ({n} awards)' for code, n in counts.most_common(150))
        prompt = f'Case products/services: {products}\n\nPSC codes of the awards:\n{listing}'
        got = {'codes': [], 'reason': 'model failed'}
        for _ in range(3):
            r = subprocess.run([str(MISTRAL), '-m', a.model, '--json', '-s', SYSTEM, '--max-tokens', '2000', '-t', '180'],
                               input=prompt, capture_output=True, text=True)
            if r.returncode == 0:
                try:
                    got = json.loads(r.stdout)
                    break
                except json.JSONDecodeError:
                    pass
        chosen = [c for c in got.get('codes') or [] if c in counts]
        done[cid] = {'products': products, 'psc_counts': dict(counts.most_common()), 'codes': chosen,
                     'reason': got.get('reason'), 'awards_kept': sum(counts[c] for c in chosen),
                     'awards_matched': sum(counts.values())}
        out_path.write_text(json.dumps(done, indent=1, ensure_ascii=False) + '\n')
        print(f"{cid}: kept {done[cid]['awards_kept']}/{done[cid]['awards_matched']} awards, codes {chosen}", flush=True)
    with (a.labels / 'matches/tier-b.tsv').open('w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(list(matches[0].keys()) + ['psc'] if matches else [])
        for m in matches:
            code = psc.get(m['contract_award_unique_key'])
            if code and code in (done.get(m['case_id']) or {}).get('codes', []):
                w.writerow(list(m.values()) + [code])


if __name__ == '__main__':
    main()
