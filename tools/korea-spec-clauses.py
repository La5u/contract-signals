#!/usr/bin/env python3
"""Home-server, stdlib-only scan. Counts only; never exports document text.

--sample N reads at most N document-link records overall (partial specifications).
One row per (bfSpecRgstNo, kind), summing all slots/months; month is earliest observed.
An empty/failed extraction has no counts; readable text with no matches has zero counts.
"""
import argparse
import csv
import gzip
import json
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

# Occurrence lexicon, not findings of restrictive intent. Alternatives within a family
# are non-overlapping; families may overlap. ASCII boundaries avoid KS/GS inside words.
# Model tokens require letters, a separator and digits (e.g. ABC-123); dates are excluded.
LEXICON = {
    'brand_model': r'모델명|제조사|상표|브랜드|(?<![A-Za-z0-9])[A-Za-z][A-Za-z0-9]{1,19}[-_/][0-9][A-Za-z0-9-]{0,19}(?![A-Za-z0-9])',
    'equivalent': r'동등\s*이상|동등품',
    'patent': r'특허|실용신안',
    'certification': r'성능인증|우수제품|인증|(?<![A-Za-z])(?:KS|ISO|NEP|GS)(?![A-Za-z])',
    'experience': r'납품실적|시공실적|실적',
    'local_firm': r'관내|소재지|지역제한',
    'sole_supplier': r'독점|유일|단독',
}


class Progress:
    def __init__(self, path, total):
        self.path, self.total, self.start = path, total, time.monotonic()
        path.parent.mkdir(parents=True, exist_ok=True)

    def update(self, done, records, error=None):
        elapsed = time.monotonic() - self.start
        rate = done / elapsed if elapsed else 0
        rec = dict(done=done, total=self.total, files_per_second=rate,
                   eta_seconds=(self.total-done)/rate if rate else None,
                   records=records, elapsed_seconds=elapsed, last_error=error)
        self.path.write_text(json.dumps(rec)+'\n')
        print(json.dumps(rec), file=sys.stderr, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out', type=Path)
    ap.add_argument('--input', type=Path, default=Path('/data/contract-signals/cache/korea/spec-texts'))
    ap.add_argument('--sample', type=int)
    ap.add_argument('--status', type=Path)
    ap.add_argument('--shard', default='0/1', help='K/N: scan every N-th file from K (run N processes, then sum the outputs by bfSpecRgstNo and kind)')
    a = ap.parse_args()
    if a.sample is not None and a.sample <= 0:
        ap.error('--sample must be positive')
    k, n = map(int, a.shard.split('/'))
    files = sorted(a.input.glob('*/*.jsonl.gz'))[k::n]
    if not files:
        ap.error('no input files')
    a.out.parent.mkdir(parents=True, exist_ok=True)
    progress = Progress(a.status or a.out.with_suffix('.status.json'), len(files))
    patterns = [re.compile(v, re.IGNORECASE) for v in LEXICON.values()]
    names = list(LEXICON)
    done = records = 0
    last_update = time.monotonic()
    progress.update(done, records)
    try:
        with tempfile.TemporaryDirectory(prefix='spec-counts-', dir=a.out.parent) as tmp:
            con = sqlite3.connect(str(Path(tmp)/'counts.sqlite'))
            con.execute('PRAGMA cache_size=-32768')
            con.execute('PRAGMA temp_store=FILE')
            con.execute('PRAGMA journal_mode=OFF')
            cols = ','.join(n+' INTEGER' for n in names)
            con.execute(f'CREATE TABLE counts(no TEXT,kind TEXT,month TEXT,chars INTEGER,{cols},PRIMARY KEY(no,kind))')
            additions = ','.join(f'{n}={n}+excluded.{n}' for n in ['chars']+names)
            sql = f'''INSERT INTO counts VALUES ({','.join('?' for _ in range(4+len(names)))})
                ON CONFLICT(no,kind) DO UPDATE SET month=min(month,excluded.month),{additions}'''
            for file in files:
                with gzip.open(file, 'rt', encoding='utf-8') as src:
                    for line in src:
                        if a.sample and records >= a.sample:
                            break
                        r = json.loads(line)
                        records += 1
                        no = str(r.get('bfSpecRgstNo') or '').strip()
                        if no:
                            text = r.get('text') or ''
                            if not isinstance(text, str):
                                raise ValueError('non-string text')
                            if not text.strip():
                                text = ''
                            counts = [sum(1 for _ in pat.finditer(text)) for pat in patterns]
                            con.execute(sql, [no,file.parent.name,file.name[:6],len(text)]+counts)
                        if records % 1000 == 0 or time.monotonic()-last_update > 20:
                            con.commit()
                            progress.update(done, records)
                            last_update = time.monotonic()
                done += 1
                con.commit()
                progress.update(done, records)
                if a.sample and records >= a.sample:
                    break
            with gzip.open(a.out, 'wt', encoding='utf-8') as out:
                w = csv.writer(out, delimiter='\t', lineterminator='\n')
                w.writerow(['bfSpecRgstNo','kind','month','chars']+names+['total']+
                           [n+'_per_10k' for n in names+['total']])
                for no,kind,month,chars,*counts in con.execute('SELECT * FROM counts ORDER BY no,kind'):
                    counts.append(sum(counts))
                    w.writerow([no,kind,month,chars]+(counts+[v*10000/chars for v in counts] if chars else ['']*(2*len(counts))))
            con.close()
        progress.update(done, records)
    except Exception as exc:
        progress.update(done, records, type(exc).__name__)
        # Exception messages can contain document fragments. Never print them.
        sys.exit(1)


if __name__ == '__main__':
    main()
