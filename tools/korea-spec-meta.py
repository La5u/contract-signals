#!/usr/bin/env python3
"""Research only: document properties of the Korean advance-spec files, for SPEC-AUTHOR and SPEC-TEMPLATE.

Reads the spec-text records (tools/korea-spec-texts.py output, <dir>/<kind>/<YYYYMM>.jsonl.gz) and writes one line per
document (archive members separately) with the name-like properties and the creation time, nothing else:

  spec_no  slot  member  names  created

names: the distinct values of author, lastSavedBy, creator, lastModifiedBy, Company, company, Author, Creator,
lastsaveby, last_saved_by and title, joined by U+001F; created: the first of created, CreationDate, CreatedDate,
create_time, as YYYY-MM-DDTHH:MM:SS (PDF D:... dates converted; time zones dropped). Run where the texts are:

  python3 -I tools/korea-spec-meta.py /data/contract-signals/cache/korea/spec-texts OUT.tsv.gz
"""
import gzip
import json
import re
import sys
from pathlib import Path

NAMES = ('author', 'lastSavedBy', 'creator', 'lastModifiedBy', 'Company', 'company', 'Author', 'Creator',
         'lastsaveby', 'last_saved_by', 'title', 'Title')
CREATED = ('created', 'CreationDate', 'CreatedDate', 'create_time')


def stamp(v):
    s = str(v or '').strip()
    m = re.match(r"(?:D:)?(\d{4})-?(\d{2})-?(\d{2})[T ]?(\d{2}):?(\d{2}):?(\d{2})", s)
    return f'{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}:{m[6]}' if m else ''


def clean(v):
    return re.sub(r'[\t\n\r\x1f]+', ' ', str(v)).strip()


def rows(meta, member=''):
    if not isinstance(meta, dict):
        return
    if isinstance(meta.get('members'), dict):
        for name, sub in meta['members'].items():
            yield from rows(sub, clean(name)[:200])
    names = sorted({clean(meta[k]) for k in NAMES if isinstance(meta.get(k), str) and clean(meta[k])})
    created = next((stamp(meta[k]) for k in CREATED if stamp(meta.get(k))), '')
    if names or created:
        yield member, '\x1f'.join(names), created


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    n = 0
    with gzip.open(str(out) + '.part', 'wt', encoding='utf-8') as w:
        for p in sorted(src.glob('*/[0-9]*.jsonl.gz')):
            with gzip.open(p, 'rt', encoding='utf-8') as f:
                for line in f:
                    if '"meta"' not in line:
                        continue
                    r = json.loads(line)
                    for member, names, created in rows(r.get('meta')):
                        w.write('\t'.join((r.get('bfSpecRgstNo') or '', str(r.get('slot') or ''), member, names,
                                           created)) + '\n')
                        n += 1
    Path(str(out) + '.part').rename(out)
    print(f'{n} documents -> {out}')


if __name__ == '__main__':
    main()
