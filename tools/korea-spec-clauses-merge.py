#!/usr/bin/env python3
"""Sum the shard outputs of tools/korea-spec-clauses.py (--shard K/N) into one counts file with the same columns:
counts and chars are summed per (bfSpecRgstNo, kind), month is the earliest, per-10k columns are recomputed. A spec whose
every part has no readable text (empty counts) stays empty (unknown).

  python3 tools/korea-spec-clauses-merge.py OUT.tsv.gz PART.tsv.gz [PART ...]
"""
import csv
import gzip
import sys


def main():
    out, parts = sys.argv[1], sys.argv[2:]
    header, merged = None, {}
    for path in parts:
        with gzip.open(path, 'rt', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter='\t')
            h = next(reader)
            header = header or h
            if h != header:
                raise SystemExit(f'{path}: different columns')
            families = [c for c in h[4:] if not c.endswith('_per_10k') and c != 'total']
            for row in reader:
                key = (row[0], row[1])
                counts = row[4:4 + len(families)]
                known = all(v != '' for v in counts)
                old = merged.get(key)
                chars = int(row[3] or 0)
                if old is None:
                    merged[key] = [row[2], chars, [int(v) for v in counts] if known else None]
                else:
                    old[0] = min(old[0], row[2])
                    old[1] += chars
                    if known:
                        old[2] = [a + int(b) for a, b in zip(old[2], counts)] if old[2] else [int(v) for v in counts]
    families = [c for c in header[4:] if not c.endswith('_per_10k') and c != 'total']
    with gzip.open(out, 'wt', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        for (no, kind), (month, chars, counts) in sorted(merged.items()):
            if counts is None or not chars:
                w.writerow([no, kind, month, chars] + [''] * (2 * (len(families) + 1)))
                continue
            counts = counts + [sum(counts)]
            w.writerow([no, kind, month, chars] + counts + [v * 10000 / chars for v in counts])
    print(f'{len(merged)} specs from {len(parts)} parts', file=sys.stderr)


if __name__ == '__main__':
    main()
