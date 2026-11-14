#!/usr/bin/env python3
"""Compare two readings of the same French administrative rulings (dir A vs dir B, each <id>/result.json).
usage: compare-france-readers.py A B ids.txt [disagreements.txt]
Prints the class confusion table (A rows, B columns), relevance and held-finding-class disagreements, and
writes the ids whose outcome class or relevance differ to disagreements.txt."""
import json, sys
from collections import Counter
from pathlib import Path


def load(d, rid):
    try:
        st = json.loads((Path(d) / rid / 'status.json').read_text())
        return json.loads((Path(d) / rid / 'result.json').read_text()) if st.get('ok') else None
    except (OSError, json.JSONDecodeError):
        return None


def summary(r):
    return {'cls': r.get('outcome_class') or 'none', 'rel': bool(r.get('relevant')),
            'held': frozenset(f.get('class') for f in r.get('findings') or [] if f.get('held')),
            'contracts': len(r.get('contracts') or [])}


a, b, ids = sys.argv[1], sys.argv[2], Path(sys.argv[3]).read_text().split()
pairs, missing, differ = Counter(), 0, []
rel = held = 0
for rid in ids:
    x, y = load(a, rid), load(b, rid)
    if x is None or y is None:
        missing += 1
        continue
    x, y = summary(x), summary(y)
    pairs[x['cls'], y['cls']] += 1
    rel += x['rel'] != y['rel']
    held += x['held'] != y['held']
    if x['cls'] != y['cls'] or x['rel'] != y['rel']:
        differ.append(f"{rid}\t{x['cls']}->{y['cls']}\trelevant {x['rel']}->{y['rel']}")
classes = sorted({k for p in pairs for k in p})
n = sum(pairs.values())
print(f'{n} compared, {missing} missing in one reading; same class {sum(v for (p, q), v in pairs.items() if p == q)}; '
      f'relevance differs {rel}; held finding classes differ {held}')
print('A \\ B\t' + '\t'.join(classes))
for p in classes:
    print(p + '\t' + '\t'.join(str(pairs[p, q]) for q in classes))
if len(sys.argv) > 4:
    Path(sys.argv[4]).write_text('\n'.join(differ) + ('\n' if differ else ''))
    print(f'{len(differ)} disagreements written to {sys.argv[4]}')
