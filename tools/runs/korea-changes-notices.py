#!/usr/bin/env python3
"""One-off (2026-11-04): the notice list for the change-history fetch (H1, H2; korea-labels-plan.md, "Term extension,
firm capacity, ..."): every labelled opening of group/targets.tsv and the comparisons in the fixed 5 % sample
(korea-group-measures.py sampled()), one line per notice with its business kinds from opnstd.sqlite `versions`
(business_type: 물품 Thng, 용역 Servc, 공사 Cnstwk, 외자 Frgcpt) so the fetch asks the right operation first.

  python3 tools/runs/korea-changes-notices.py   -> group/changes-notices.txt ("notice<TAB>ord<TAB>Kind,...")
"""
import importlib.util
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('group', ROOT / 'tools/korea-group-measures.py')
group = importlib.util.module_from_spec(spec)
spec.loader.exec_module(group)
BASE = Path.home() / '.cache/contract-signals/korea'
KIND = {'물품': 'Thng', '용역': 'Servc', '공사': 'Cnstwk', '외자': 'Frgcpt'}


def main():
    chosen = {}
    for n, o, _, role in group.read_targets():
        if role == 'label' or group.sampled(n, o):
            chosen.setdefault(n, o)
    kinds = defaultdict(list)
    db = sqlite3.connect(f'file:{BASE / "opnstd.sqlite"}?mode=ro', uri=True)
    for notice, business in db.execute('SELECT notice_no, business_type FROM versions WHERE notice_no IS NOT NULL'):
        n = (notice or '')[:13] if (notice or '').startswith('R') else (notice or '')[:11]
        k = next((v for key, v in KIND.items() if key in (business or '')), None)
        if n in chosen and k and k not in kinds[n]:
            kinds[n].append(k)
    out = BASE / 'group/changes-notices.txt'
    with out.open('w', encoding='utf-8') as f:
        for n, o in chosen.items():
            f.write(f'{n}\t{o}\t{",".join(kinds.get(n, []))}\n')
    print(f'{len(chosen)} notices, {sum(1 for n in chosen if kinds.get(n))} with a known kind -> {out}')


if __name__ == '__main__':
    main()
