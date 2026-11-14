#!/usr/bin/env python3
"""Raw R12 measures, existing pooled labels; no names, contacts or supplier IDs exported.

Reads contracts in place, never copies opnstd.sqlite. SQLite histories/spill live in
--temp (default ~/.cache/contract-signals/spill); no DuckDB or /tmp spill is used.
Run with systemd-run --user -p MemoryMax=6G -p MemorySwapMax=0.
--sample N bounds each source; histories/coverage then are partial, not calibration.
--rate designs one CV range per measure on folds 1-4 and confirms on frozen fold 0.
"""
import csv
import gzip
import importlib.util
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location('r12_patterns', Path(__file__).with_name('korea-pattern-checks.py'))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
FAMILIES = list(p.load_module('r12_lexicon', 'korea-spec-clauses.py').LEXICON) + ['total']
DENSITIES = ['R12 '+n+' per 10k chars' for n in FAMILIES]
PRIOR = ["R12 winner prior single-bid wins at buyer", "R12 winner prior single-bid share at buyer"]
JOINT = ['R12 single-bid '+n+' per 10k chars' for n in FAMILIES]
MEASURES = DENSITIES + PRIOR + JOINT


def notice(value):
    value = str(value or '').strip()
    if re.fullmatch(r'\d{11,}', value, re.ASCII):
        return value[:11]
    m = re.fullmatch(r'(R\d{2}[A-Z]{2}\d{8})\d*', value, re.ASCII)
    return m[1] if m else value


def source_rows(files, a, progress, stage):
    n = 0
    for file in files:
        if a.sample_year and file.name[:4] != str(a.sample_year):
            continue
        with gzip.open(file, 'rt', encoding='utf-8-sig') as src:
            for line in src:
                if a.sample and n >= a.sample:
                    progress.update(stage,n,n)
                    return
                n += 1
                if n % 10000 == 0:
                    progress.update(stage,n,a.sample)
                yield json.loads(line)
    progress.update(stage,n,n)


def metadata(con, a):
    # Same eight-column export schema as p.metadata; erase supplier BEFORE disk insertion.
    con.execute('CREATE TABLE meta(id TEXT,buyer TEXT,grp TEXT,cas TEXT,weight TEXT,value TEXT,supplier TEXT,year TEXT)')
    with gzip.open(a.rows, 'rt', encoding='utf-8') as src:
        rows = csv.reader(src, delimiter='\t')
        if next(rows)[:8] != p.META:
            raise ValueError('unexpected metadata schema')
        for row in rows:
            if a.sample_year and row[7] != str(a.sample_year):
                continue
            con.execute('INSERT INTO meta VALUES (?,?,?,?,?,?,?,?)',row[:6]+['',row[7]])
    con.execute('CREATE INDEX meta_id ON meta(id)')
    con.commit()


def contracts(con, a, progress):
    lc = p.load_module('r12_labels','korea-label-checks.py')
    bids = lc.Bids(a.bids, Path('/nonexistent-r12-history'))
    buyers = {r[0] for r in con.execute('SELECT DISTINCT buyer FROM meta')}
    suppliers = {}  # Raw IDs only in memory; disk gets run-local integers.
    con.execute('CREATE TABLE c(no TEXT PRIMARY KEY,b TEXT,s INTEGER,d INTEGER,n TEXT,o TEXT,bids INTEGER)')
    for source in [a.base/'opnstd.sqlite',a.base/'opnstd-pre2010.sqlite']:
        db = Path(os.environ.get('KOREA_CONTRACTS_DB',str(source))) if source.name=='opnstd.sqlite' else source
        if not db.exists():
            if source.name=='opnstd.sqlite':
                raise FileNotFoundError('contracts DB missing')
            continue
        with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as src:
            query = '''SELECT cntrct_no,buyer_code,supplier_bizrno,signed,notice_no,notice_ord
                       FROM versions WHERE coalesce(ord,0)=0'''
            # Do NOT filter histories to sample-year: earlier wins must remain available.
            n = 0
            for no,b,s,signed,nt,order in p.limited(src.execute(query),a.sample):
                n += 1
                if b in buyers:
                    sid = suppliers.setdefault(s,len(suppliers)+1) if s else None
                    nt,order = notice(nt),str(order or '').zfill(3)
                    opening = bids.opening(nt,order,s) if nt else None
                    count = opening['bids'] if opening else None
                    con.execute('INSERT OR IGNORE INTO c VALUES (?,?,?,?,?,?,?)',
                                (no,b,sid,p.day(signed),nt,order,count))
                if n % 10000 == 0:
                    con.commit()
                    progress.update('contracts '+source.name,n,a.sample)
            con.commit()
            progress.update('contracts '+source.name,n,n)
    bids.con.close()
    con.executescript('CREATE INDEX c_pair ON c(b,s,d); CREATE INDEX c_notice ON c(n);')


def links(con, a, progress):
    con.execute('CREATE TABLE links(n TEXT,spec TEXT,PRIMARY KEY(n,spec))')
    # Same reverse link as S1-S4, without reading any names/objections from the DB.
    if a.sources.exists():
        with sqlite3.connect(f'file:{a.sources}?mode=ro',uri=True) as src:
            n = 0
            for sp,nt in p.limited(src.execute('SELECT spec_no,notice FROM spec_notices'),a.sample):
                con.execute('INSERT OR IGNORE INTO links VALUES (?,?)',(notice(nt),str(sp)))
                n += 1
                if n % 100000 == 0:
                    con.commit()
                    progress.update('reverse spec links',n,a.sample)
            progress.update('reverse spec links',n,n)
    else:
        # Raw-cache fallback for an unbuilt new-sources.sqlite.
        files = sorted((a.base/'prespec').glob('spec-*/*.jsonl.gz'))
        if not files:
            raise FileNotFoundError('neither spec_notices DB nor raw prespec files available')
        for r in source_rows(files,a,progress,'raw reverse links'):
            for nt in re.split(r'[,\s]+',r.get('bidNtceNoList') or ''):
                if nt and r.get('bfSpecRgstNo'):
                    con.execute('INSERT OR IGNORE INTO links VALUES (?,?)',(notice(nt),str(r['bfSpecRgstNo'])))
    progress.update('reverse links ready',p.scalar(con,'SELECT count(*) FROM links',()),None)
    for r in source_rows(sorted((a.base/'bids/announcements').glob('*/*.jsonl.gz')),a,progress,'announcements'):
        if r.get('bidNtceNo') and r.get('bfSpecRgstNo'):
            con.execute('INSERT OR IGNORE INTO links VALUES (?,?)',(notice(r['bidNtceNo']),str(r['bfSpecRgstNo'])))
    con.commit()


def specifications(con, a, progress):
    cols = ','.join('x'+str(i)+' REAL' for i in range(len(FAMILIES)))
    con.execute(f'CREATE TABLE specs(sp TEXT PRIMARY KEY,chars INTEGER,{cols})')
    # Only raw counts are ingested. Recompute density after combining distinct specs;
    # never average densities of differently sized documents.
    with gzip.open(a.specs, 'rt', encoding='utf-8') as src:
        reader = csv.DictReader(src,delimiter='\t')
        n = 0
        for r in p.limited(reader,a.sample):
            n += 1
            chars = int(r['chars'])
            if chars > 0:
                counts = [int(r[k]) for k in FAMILIES]
                old = con.execute('SELECT * FROM specs WHERE sp=?',(r['bfSpecRgstNo'],)).fetchone()
                # The scanner emits one row per spec/kind. Cross-kind duplicate IDs
                # are ambiguous: refuse instead of silently multiplying text.
                if old:
                    raise ValueError('duplicate spec identifier in count input')
                con.execute('INSERT INTO specs VALUES ('+','.join('?' for _ in range(2+len(FAMILIES)))+')',
                            [r['bfSpecRgstNo'],chars]+counts)
            if n % 100000 == 0:
                con.commit()
                progress.update('spec counts',n,a.sample)
    con.commit()
    progress.update('spec counts',n,n)


def measures(con, progress):
    sums = ','.join(f'sum(s.x{i})*10000.0/sum(s.chars) x{i}' for i in range(len(FAMILIES)))
    con.execute(f'''CREATE TABLE density AS SELECT l.n,{sums} FROM links l
                    JOIN specs s ON s.sp=l.spec GROUP BY l.n''')
    con.execute('CREATE UNIQUE INDEX density_n ON density(n)')
    # Group by date before the window so same-day contracts never count as earlier.
    con.executescript('''CREATE TABLE daily AS SELECT b,s,d,count(*) wins,
        sum(bids=1) singles,sum(bids IS NULL) missing FROM c WHERE s IS NOT NULL AND d IS NOT NULL GROUP BY b,s,d;
        CREATE TABLE history AS SELECT b,s,d,
        sum(wins) OVER w wins,sum(singles) OVER w singles,sum(missing) OVER w missing
        FROM daily WINDOW w AS (PARTITION BY b,s ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING);
        CREATE UNIQUE INDEX history_key ON history(b,s,d);''')
    progress.update('measures ready',p.scalar(con,'SELECT count(*) FROM c',()),None)


def values(con, row):
    c = con.execute('SELECT b,s,d,n,bids FROM c WHERE no=?',(row[0],)).fetchone()
    if not c:
        return None
    b,s,d,nt,bid_count = c
    out = dict.fromkeys(MEASURES)
    density = con.execute('SELECT * FROM density WHERE n=?',(nt,)).fetchone()
    if density:
        out.update(zip(DENSITIES,density[1:]))
        if bid_count == 1:
            out.update(zip(JOINT,density[1:]))
    if s is not None and d is not None:
        wins,singles,missing = con.execute('SELECT wins,singles,missing FROM history WHERE b=? AND s=? AND d=?',(b,s,d)).fetchone()
        if not missing:
            out[PRIOR[0]] = singles or 0
            out[PRIOR[1]] = (singles or 0)/wins if wins else None
    return out


def frozen_rate(path, out, sample, progress):
    h = p.load_module('r12_holdout','korea-pattern-holdout.py')
    names,rows = h.read(path)
    design = [r for r in rows if h.fold(r)!=0]
    holdout = [r for r in rows if h.fold(r)==0]
    results = {}
    for name in names:
        known_design = [r for r in design if r['checks'][name] is not None]
        got = h.choose(known_design,name) if known_design else 'no known design values'
        known = [r for r in holdout if r['checks'][name] is not None]
        result = dict(known_design=len(known_design),
                      holdout_labelled=sum('combined' in r['groups'] for r in known),
                      holdout_comparison=sum('comparison' in r['groups'] for r in known))
        if isinstance(got,str):
            result.update(reason=got,design_accepted=False)
        else:
            lo,hi,accepted,gain,se = got
            rated = h.curves.rated(known,name,[('chosen',lo,hi)])[0] if result['holdout_labelled'] and result['holdout_comparison'] else {}
            if rated and not accepted:
                rated.update(decision_points=0.0,decision='no points (range not accepted)')
            result.update(design_interval=[lo,hi],design_accepted=accepted,design_gain=gain,design_gain_se=se,holdout=rated)
        results[name] = result
        progress.update('frozen-fold calibration',len(results),len(names))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(dict(sample=sample,measures=results),indent=1,default=float)+'\n')


def main():
    ap = p.parser(__doc__)
    ap.add_argument('--specs',type=Path,required=True,help='server raw-count TSV.gz')
    ap.add_argument('--sources',type=Path,help='new-sources.sqlite containing spec_notices')
    ap.add_argument('--bids',type=Path,help='existing korea-bid-features.py SQLite output')
    a = ap.parse_args()
    a.sources = a.sources or a.base/'new-sources.sqlite'
    a.bids = a.bids or a.base/'bid-features-2026-11-02.sqlite'
    progress = p.Progress(a.status or a.out.with_suffix('.status.json'))
    try:
        with p.workspace(a) as tmp:
            con = p.connect(Path(tmp)/'r12.sqlite')
            metadata(con,a)
            contracts(con,a,progress)
            links(con,a,progress)
            specifications(con,a,progress)
            measures(con,progress)
            coverage = dict(zip(['pooled_rows','contract_link','notice_link','spec_link','readable_spec','single_bid_readable_spec'],
                con.execute('''SELECT count(*),count(c.no),sum(c.n!=''),
                sum(EXISTS(SELECT 1 FROM links l WHERE l.n=c.n)),count(d.n),sum(d.n IS NOT NULL AND c.bids=1)
                FROM meta m LEFT JOIN c ON c.no=m.id LEFT JOIN density d ON d.n=c.n''').fetchone()))
            known = dict.fromkeys(MEASURES,0)
            def get(row):
                result = values(con,row)
                if result:
                    for name,value in result.items():
                        known[name] += value is not None
                return result
            n = p.write_rows(con,a,MEASURES,[],get)
            con.close()
        summary = dict(sample=bool(a.sample),history_scope='partial' if a.sample else 'all available',coverage=coverage,known_per_measure=known)
        a.out.with_suffix('.summary.json').write_text(json.dumps(summary,indent=1)+'\n')
        print(json.dumps(summary),flush=True)
        if a.rate:
            progress.update('frozen-fold calibration',0,len(MEASURES))
            frozen_rate(a.out,a.rate,bool(a.sample),progress)
        progress.update('done',n,n)
    except Exception as exc:
        progress.update('failed',0,error=type(exc).__name__)
        print('failed: '+type(exc).__name__+' (source values suppressed)',file=sys.stderr)
        sys.exit(1)


if __name__=='__main__':
    main()
