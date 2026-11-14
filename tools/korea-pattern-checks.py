#!/usr/bin/env python3
"""Korean investigator measures on existing case-placebo export labels (no label reconstruction).

SRC OUT retain the export's eight metadata columns. Numeric cells are raw values; empty means
unknown. Only R20/R22 use s/c/u. --rate reuses korea-curves.Data/cv_range/best_range/rated.
--sample N bounds each source to N records (and bid input to N records); history is then partial,
not a population estimate. Spill contains only IDs, hashes and numeric values, never contact text.
"""
import argparse
import csv
import datetime as dt
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

BASE = Path.home() / '.cache/contract-signals/korea'
META = ['id', 'buyer', 'group', 'case', 'weight', 'value', 'supplier', 'year']
MEASURES = ['R6 amendment change pct', 'R7a consecutive private years', 'R7b same-day private count',
            'R8 competing elsewhere distance days', 'R9 earlier competitive distance days',
            'R17 earlier design distance days', 'R19 shared contact distance days', 'R6 last version elapsed days']
BINARY = ['R20 signed before opening', 'R22 competitive without notice']
COMPETITIVE = {'일반경쟁', '제한경쟁', '지명경쟁'}
SOLE = re.compile(r'^(국가계약법 제26조제1항2호|지방계약법 제25조제1항4호)')


def day(s):
    try:
        return dt.date.fromisoformat((s or '')[:10]).toordinal()
    except (ValueError, TypeError):
        return None


def number(s):
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except (ValueError, TypeError):
        return None


def title_hash(s):
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]|〔[^〕]*〕|<[^>]*>', '', s or '')
    s = re.sub(r'[\d\s.,~\-_·()\[\]년도차분기월]+', '', s)
    return hashlib.sha256(s.encode()).hexdigest() if s else None


def load_module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument('rows', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--base', type=Path, default=BASE)
    p.add_argument('--temp', type=Path, default=Path.home() / '.cache/contract-signals/spill')
    p.add_argument('--sample', type=int, help='positive maximum records per source; incomplete histories, smoke test only')
    p.add_argument('--sample-year', type=int, help='sample only this calendar year (requires --sample)')
    p.add_argument('--rate', type=Path, help='write aggregate curve/rating JSON using the existing export labels')
    p.add_argument('--status', type=Path, help='progress JSON (done/total, rate, ETA, last error)')
    return p


class Progress:
    def __init__(self, path):
        self.path, self.start = path, time.monotonic()
        self.update('starting', 0)

    def update(self, stage, done, total=None, error=None):
        elapsed = time.monotonic() - self.start
        rate = done / elapsed if elapsed else 0
        rec = dict(stage=stage, done=done, total=total, rate=rate,
                   eta_seconds=(total-done)/rate if total is not None and rate else None,
                   elapsed_seconds=elapsed, last_error=error)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(rec) + '\n')
        print(f'{stage}: {done} records; elapsed {elapsed:.1f}s', file=sys.stderr, flush=True)


def limited(rows, sample):
    return itertools.islice(rows, sample) if sample else rows


def workspace(a):
    if a.sample_year and not a.sample:
        raise ValueError('--sample-year requires --sample')
    if a.sample is not None and a.sample <= 0:
        raise ValueError('--sample must be positive')
    a.temp = a.temp.expanduser().resolve()
    if a.temp == Path('/tmp') or Path('/tmp') in a.temp.parents:
        raise ValueError('--temp must be disk-backed, outside /tmp')
    a.temp.mkdir(parents=True, exist_ok=True)
    os.environ['SQLITE_TMPDIR'] = str(a.temp)
    os.environ['TMPDIR'] = str(a.temp)
    return tempfile.TemporaryDirectory(prefix='korea-pattern-', dir=a.temp)


def connect(path):
    con = sqlite3.connect(path)
    con.execute('PRAGMA cache_size=-65536')  # resource budget, not a check threshold
    con.execute('PRAGMA temp_store=FILE')
    con.execute('PRAGMA journal_mode=OFF')
    return con


def metadata(con, path):
    con.execute('CREATE TABLE meta(id TEXT,buyer TEXT,grp TEXT,cas TEXT,weight TEXT,value TEXT,supplier TEXT,year TEXT)')
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t')
        if next(r)[:8] != META:
            raise ValueError('expected existing korea-case-placebo export metadata')
        con.executemany('INSERT INTO meta VALUES (?,?,?,?,?,?,?,?)', (x[:8] for x in r))
    con.executescript('CREATE INDEX meta_id ON meta(id); CREATE INDEX meta_buyer ON meta(buyer);')
    con.commit()


def scan(con, a, progress):
    """Sequential source reads; compact hashed histories on disk, target-office records only."""
    buyers = {r[0] for r in con.execute('SELECT DISTINCT buyer FROM meta')}
    con.executescript('''CREATE TABLE v(no TEXT PRIMARY KEY,d INT,method TEXT,bt TEXT,b TEXT,s TEXT,
       notice TEXT,opening INT,sole INT,nm TEXT,design INT,u TEXT);
       CREATE TABLE amounts(no TEXT,ord INT,amount REAL,d INT,PRIMARY KEY(no,ord));
       CREATE TABLE wins(s TEXT,bt TEXT,d INT,b TEXT,PRIMARY KEY(s,bt,d,b));''')
    for db in [a.base / 'opnstd.sqlite', a.base / 'opnstd-pre2010.sqlite']:
        if not db.exists():
            continue
        with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as src:
            query = 'SELECT cntrct_no,ord,signed,method,amount,total_amount,business_type,buyer_code,supplier_bizrno,notice_no,opening_date,legal_ref,name,unty_no FROM versions'
            n = 0
            args = ()
            if a.sample_year:
                query += ' WHERE signed>=? AND signed<?'
                args = (f'{a.sample_year}-01-01',f'{a.sample_year+1}-01-01')
            for no, o, signed, m, amount, total, bt, b, s, notice, opening, legal, name, u in limited(src.execute(query,args), a.sample):
                n += 1
                d = day(signed)
                if (o or 0) == 0 and d and s and m in COMPETITIVE:
                    con.execute('INSERT OR IGNORE INTO wins VALUES (?,?,?,?)', (s, bt, d, b))
                if b in buyers:
                    amount = number(total if total is not None else amount)
                    con.execute('INSERT OR IGNORE INTO amounts VALUES (?,?,?,?)', (no, o or 0, amount,d))
                    if (o or 0) == 0 and d:
                        con.execute('INSERT OR IGNORE INTO v VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
                                    (no,d,m,bt,b,s,(notice or '').strip(),day(opening),bool(SOLE.match(legal or '')),
                                     title_hash(name),bt == '용역' and '설계' in (name or ''),u))
                if n % 100000 == 0:
                    con.commit()
                    progress.update('versions ' + db.name, n, a.sample)
            con.commit()
            progress.update('versions ' + db.name, n, a.sample)
    con.executescript('''CREATE INDEX v_pair ON v(b,s,d); CREATE INDEX v_title ON v(b,nm,d);
       CREATE INDEX wins_pair ON wins(s,bt); CREATE INDEX v_unty ON v(u);''')


def contacts(con, a, progress):
    """Scan locally/mounted sequentially; never SSH or persist/print raw contact strings."""
    con.executescript('CREATE TABLE contact(no TEXT,kind TEXT,ident TEXT); CREATE TABLE valid(ident TEXT PRIMARY KEY);')
    # The links database sits on the sshfs mount (random reads ~124 KB/s, 5 h): the runner copies it locally first.
    db = Path(os.environ.get('KOREA_LINKS_DB') or a.base / 'opnstd-links.sqlite')
    if not db.exists():
        return
    con.execute('CREATE TABLE used(ident TEXT PRIMARY KEY)')
    with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as src:
        n = 0
        for u, o, t, addr in limited(src.execute('SELECT unty_no,ord,supplier_tel,supplier_address FROM links'), a.sample):
            n += 1
            if n % 100000 == 0:
                con.commit()
                progress.update('contact links',n,a.sample)
            target = con.execute('SELECT no FROM v WHERE u=?',(u,)).fetchone() if int(o or 0)==0 else None
            if target:
                for kind, ident in [('t',t), ('a',addr)]:
                    if ident is not None:
                        ident = str(ident)
                        con.execute('INSERT INTO contact VALUES (?,?,?)', (target[0],kind,ident))
                        con.execute('INSERT OR IGNORE INTO used VALUES (?)',(ident,))
        progress.update('contact links', n, a.sample)
        n = 0
        for ident, raw in limited(src.execute('SELECT id,value FROM strings'), a.sample):
            n += 1
            if n % 100000 == 0:
                con.commit()
                progress.update('contact validity',n,a.sample)
            if con.execute('SELECT 1 FROM used WHERE ident=?',(str(ident),)).fetchone() and any(ch.isalpha() or ch in '123456789' for ch in (raw or '')):
                con.execute('INSERT OR IGNORE INTO valid VALUES (?)', (str(ident),))
        progress.update('contact validity', n, a.sample)
    con.executescript('DELETE FROM contact WHERE ident NOT IN (SELECT ident FROM valid); CREATE INDEX contact_ident ON contact(kind,ident); CREATE INDEX contact_no ON contact(no);')
    con.commit()


def scalar(con, sql, args):
    return con.execute(sql, args).fetchone()[0]


def measures(con, v):
    no,d,m,bt,b,s,notice,opening,sole,nm,design,u = v
    out = dict.fromkeys(MEASURES)
    if bt == '공사':
        seq = list(con.execute('SELECT ord,amount,d FROM amounts WHERE no=? ORDER BY ord', (no,)))
        # A missing original/latest amount stays unknown; do not skip to a convenient valid version.
        if seq and seq[0][0] == 0 and seq[0][1] is not None and seq[0][1]>0 and seq[-1][1] is not None:
            out[MEASURES[0]] = 100 * (seq[-1][1] / seq[0][1] - 1)
        if seq and seq[-1][2] is not None:
            out[MEASURES[7]] = seq[-1][2]-d
    if m == '수의계약' and s:
        year = dt.date.fromordinal(d).year
        years = {dt.date.fromordinal(x[0]).year for x in con.execute("SELECT d FROM v WHERE b=? AND s=? AND method='수의계약' AND d<=?", (b,s,d))}
        run = 0
        while year-run in years:
            run += 1
        out[MEASURES[1]] = run
        out[MEASURES[2]] = scalar(con,"SELECT COUNT(*) FROM v WHERE b=? AND s=? AND d=? AND method='수의계약'",(b,s,d))
        if sole:
            out[MEASURES[3]] = scalar(con,'SELECT MIN(ABS(d-?)) FROM wins WHERE s=? AND bt=? AND b!=?',(d,s,bt,b))
        if nm:
            out[MEASURES[4]] = scalar(con,"SELECT MIN(?-d) FROM v WHERE b=? AND nm=? AND d<? AND method IN ('일반경쟁','제한경쟁','지명경쟁')",(d,b,nm,d))
    if s and bt in ('공사','물품'):
        out[MEASURES[5]] = scalar(con,'SELECT MIN(?-d) FROM v WHERE b=? AND s=? AND design=1 AND d<?',(d,b,s,d))
    if s:
        out[MEASURES[6]] = scalar(con,'''SELECT MIN(ABS(v.d-?)) FROM contact own JOIN contact other
          ON own.kind=other.kind AND own.ident=other.ident JOIN v ON v.no=other.no
          WHERE own.no=? AND v.b=? AND v.s!=?''',(d,no,b,s))
    out[BINARY[0]] = ('s' if d < opening else 'c') if opening else 'u'
    if not notice or not opening:
        out[BINARY[0]] = 'u'
    out[BINARY[1]] = ('c' if notice else 's') if m in COMPETITIVE else 'u'
    return out


def write_rows(con, a, names, binary, get):
    a.out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with gzip.open(a.out, 'wt', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(META + names + binary)
        for row in con.execute('SELECT * FROM meta ORDER BY rowid'):
            vals = get(row)
            if a.sample and vals is None:
                continue
            vals = vals or {}
            w.writerow(list(row) + [vals.get(k) if vals.get(k) is not None else '' for k in names] + [vals.get(k,'u') for k in binary])
            n += 1
    print(f'output rows: {n}; history scope: {"partial sample (not population calibration)" if a.sample else "all available source records"}', flush=True)
    return n


def rate(path, out, sample=False):
    """Reuse exported group/case/weight exactly and existing rating, no minimum-count cutoffs."""
    curves = load_module('korea_pattern_curves', 'korea-curves.py')
    np = curves.np
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        names = reader.fieldnames[8:]
        rows = []
        for x in reader:
            checks = {k: number(x[k]) for k in names if k not in BINARY}
            checks.update({k: None if x[k] == 'u' else x[k] == 's' for k in names if k in BINARY})
            checks['_amount'] = number(x['value'])
            rows.append(dict(id=x['id'], buyer=x['buyer'], case=x['case'] or None,
                             weight=float(x['weight']), groups=['combined'] if x['group']=='label' else ['comparison'], checks=checks))
    results = {}
    print('| Measure | [a, b) | CV accepts | Labelled share | Comparison share | LR [95%] |')
    print('|---|---|---|---|---|---|')
    for name in names:
        known = [r for r in rows if r['checks'][name] is not None]
        result = dict(known_labelled=sum('combined' in r['groups'] for r in known),
                      known_comparison=sum('comparison' in r['groups'] for r in known))
        results[name] = result
        if not result['known_labelled'] or not result['known_comparison']:
            result.update(interval=None, accepted=False, reason='missing labelled or comparison values')
        elif name in BINARY:
            rs = [dict(r,checks={name:curves.lc.status(r['checks'][name])}) for r in rows]
            res = curves.pp.analyse(rs, name)
            result.update(binary=True, rated=res, decision=curves.pp.decide(res))
        else:
            d = curves.Data(rows, name)
            pct = np.unique(np.quantile(d.comp_x, np.arange(1,100)/100))
            cell, ncell = d.cells(pct), len(pct)+1
            # cv_range has no zero-fold guard; lack of held-out support is unknown, never accepted.
            support = sum(np.any(d.lab & (d.fold==k)) and np.any(~d.lab & (d.fold==k)) for k in range(curves.FOLDS))
            if support < 2:
                result.update(interval=None, accepted=False, reason='fewer than two scorable folds')
            else:
                matrix, folds = curves.cv_range(d,cell,ncell)
                if not np.isfinite(matrix).any():
                    result.update(interval=None, accepted=False, reason='no eligible enriched interval')
                else:
                    i,j = np.unravel_index(np.argmin(matrix),matrix.shape)
                    gains = []
                    for k,f in enumerate(folds):
                        if f is not None:
                            a,b = curves.best_range(d,cell,ncell,mask=d.fold!=k)
                            gains.append(float(np.log(2)-f[a,b]))
                    mean,se = float(np.mean(gains)),float(np.std(gains,ddof=1)/np.sqrt(len(gains)))
                    accepted = bool(np.isfinite(mean) and np.isfinite(se) and mean>se)
                    lo,hi = -math.inf if i==0 else float(pct[i-1]), math.inf if j==ncell else float(pct[j-1])
                    res = curves.rated(rows,name,[('chosen',lo,hi)])[0]
                    if not accepted:
                        res['decision_points'] = 0.0
                        res['decision'] = 'no points (range not accepted)'
                    result.update(interval=[lo,hi], accepted=accepted, gain=mean, gain_se=se, rated=res,
                                  decision=res['decision'] if accepted else 'no points (range not accepted)')
        res = result.get('rated',{})
        result['labelled_share'] = res.get('combined',{}).get('rate')
        result['comparison_share'] = res.get('comparison',{}).get('rate')
        print(f"| {name} | {result.get('interval', 'binary')} | {result.get('accepted','binary')} | {result['labelled_share']} | {result['comparison_share']} | {res.get('lr_shrunk')} {res.get('lr_ci')} |",flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(sample=sample,history_scope='partial' if sample else 'all available',measures=results),indent=1,default=float)+'\n')


def main():
    a = parser(__doc__).parse_args()
    progress = Progress(a.status or a.out.with_suffix('.status.json'))
    try:
        with workspace(a) as tmp:
            con = connect(Path(tmp)/'history.sqlite')
            metadata(con,a.rows)
            if a.sample_year:
                con.execute('DELETE FROM meta WHERE year!=?',(str(a.sample_year),))
            scan(con,a,progress)
            contacts(con,a,progress)
            def get(row):
                v = con.execute('SELECT * FROM v WHERE no=?',(row[0],)).fetchone()
                return measures(con,v) if v else None
            n = write_rows(con,a,MEASURES,BINARY,get)
            con.close()
        if a.rate:
            rate(a.out,a.rate,bool(a.sample))
        progress.update('done',n,n)
    except Exception as exc:
        progress.update('failed',0,error=type(exc).__name__)
        raise


if __name__ == '__main__':
    main()
