#!/usr/bin/env python3
"""Private link table for the open-standard contracts: the people and contact fields that normalize-korea-opnstd.py
leaves out of opnstd.sqlite (DROPPED) because that database feeds the public site. Officers, CEOs, the winner's
address and telephone are links for finding connections and for private investigations (owner 2026-11-04); this
table stays in the private cache and is never published.

  python3 -I tools/korea-opnstd-links.py   -> ~/.cache/contract-signals/korea/opnstd-links.sqlite
Reads every opnstd-contracts*/ *.jsonl.gz; key (unty_no, ord) as in opnstd.sqlite `versions`. Rebuilds from scratch.
Compact (21 M rows): every other column is an integer id into `strings` (id, value), since officers, phones, CEOs and
addresses repeat; the view `links_text` gives the text. No secondary indexes (add one when a question needs it), e.g.
  SELECT * FROM links_text WHERE supplier_tel = '0419527373'
"""
import gzip
import json
import sqlite3
from pathlib import Path

BASE = Path.home() / '.cache/contract-signals/korea'
OUT = BASE / 'opnstd-links.sqlite'
COLUMNS = (
    ('unty_no', 'untyCntrctNo'), ('ord', 'cntrctOrd'), ('signed', 'cntrctCnclsDate'), ('buyer_code', 'cntrctInsttCd'),
    ('buyer_dept', 'cntrctInsttChrgDeptNm'), ('buyer_officer', 'cntrctInsttOfclNm'), ('buyer_tel', 'cntrctInsttOfclTel'),
    ('buyer_email', 'cntrctInsttOfcl'), ('demand_code', 'dmndInsttCd'), ('demand_dept', 'dmndInsttOfclDeptNm'),
    ('demand_officer', 'dmndInsttOfclNm'), ('demand_tel', 'dmndInsttOfclTel'), ('demand_email', 'dmndInsttOfclEmailAdrs'),
    ('supplier_bizrno', 'rprsntCorpBizrno'), ('supplier_name', 'rprsntCorpNm'), ('supplier_ceo', 'rprsntCorpCeoNm'),
    ('supplier_officer', 'rprsntCorpOfclNm'), ('supplier_address', 'rprsntCorpAdrs'), ('supplier_tel', 'rprsntCorpContactTel'),
)


def main():
    part = OUT.with_suffix('.part')
    part.unlink(missing_ok=True)
    db = sqlite3.connect(part)
    db.execute(f'CREATE TABLE links (unty_no TEXT, ord TEXT, signed TEXT, '
               f'{", ".join(c + " INTEGER" for c, _ in COLUMNS[3:])}, PRIMARY KEY (unty_no, ord)) WITHOUT ROWID')
    db.execute('CREATE TABLE strings (id INTEGER PRIMARY KEY, value TEXT)')
    db.execute('CREATE VIEW links_text AS SELECT unty_no, ord, signed, '
               + ', '.join(f'(SELECT value FROM strings WHERE id = l.{c}) AS {c}' for c, _ in COLUMNS[3:]) + ' FROM links l')
    sql = f'INSERT OR REPLACE INTO links VALUES ({", ".join("?" * len(COLUMNS))})'
    ids = {}
    intern = lambda v: None if v is None else ids.setdefault(v, len(ids) + 1)
    files = sorted(p for d in ('opnstd-contracts-pre2010', 'opnstd-contracts') for p in (BASE / d).glob('*.jsonl.gz'))
    rows = 0
    for f in files:
        with gzip.open(f, 'rt', encoding='utf-8') as lines:
            batch = []
            for line in lines:
                r = json.loads(line)
                v = [(r.get(k) or '').strip() or None for _, k in COLUMNS]
                batch.append((*v[:3], *(intern(x) for x in v[3:])))
            db.executemany(sql, batch)
            rows += len(batch)
        db.commit()
    db.executemany('INSERT INTO strings VALUES (?, ?)', ((i, v) for v, i in ids.items()))
    db.execute('CREATE UNIQUE INDEX strings_value ON strings (value)')
    keys = db.execute('SELECT count(*) FROM links').fetchone()[0]
    filled = {c: db.execute(f'SELECT count({c}) FROM links').fetchone()[0] for c, _ in COLUMNS[4:]}
    db.commit()
    db.close()
    part.rename(OUT)
    print(f'{len(files)} files, {rows} rows, {keys} keys, {len(ids)} distinct strings -> {OUT}')
    print(', '.join(f'{c} {n / keys:.0%}' for c, n in filled.items()))


if __name__ == '__main__':
    main()
