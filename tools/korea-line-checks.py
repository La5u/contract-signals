#!/usr/bin/env python3
"""Raw Korean goods-line R4/R5a/R16 measures; existing export labels, no network.

Run under systemd-run --user -p MemoryMax=6G -p MemorySwapMax=0.
--sample bounds each input source independently: incomplete histories, never calibration.
--rate chooses ranges on folds 1-4 and confirms unchanged on frozen fold 0.
No source rows, names, contacts or supplier identifiers are written to the repository.
"""
import importlib.util
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

import duckdb

spec = importlib.util.spec_from_file_location('line_patterns', Path(__file__).with_name('korea-pattern-checks.py'))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
MEASURES = ['R4 own supplier log price ratio', 'R4 own supplier prior distance days',
            'R4 any supplier log price ratio', 'R4 any supplier prior distance days',
            'R5a line log ratio SD', 'R5a line mean log ratio', 'R16 awarded notice quantity ratio']


def ident(value):
    return str(value or '').strip()


def ingest(con, table, files, fields, projection, a, progress, stage):
    """DuckDB streams projected JSON columns; source text never enters Python batches."""
    n, last = 0, time.monotonic()
    columns = '{'+','.join("'"+field+"':'VARCHAR'" for field in fields)+'}'
    for file in files:
        if a.sample_year and file.name[:4] != str(a.sample_year):
            continue
        if a.sample and n >= a.sample:
            break
        limit = f' LIMIT {a.sample-n}' if a.sample else ''
        # Missing keys become NULL, including fields absent in older schemas.
        sql = f'''INSERT INTO {table} SELECT {projection} FROM
                  (SELECT * FROM read_json(?,format='newline_delimited',compression='gzip',
                   columns={columns}) {limit})'''
        n += con.execute(sql,[str(file)]).fetchone()[0]
        if time.monotonic() - last > 20:
            progress.update(stage,n,a.sample)
            last = time.monotonic()
    progress.update(stage, n, n)


def insert(con, table, batch):
    if batch:
        # Columnar ingestion avoids DuckDB executemany's per-record transaction overhead.
        import numpy as np
        columns = list(zip(*batch))
        frame = {f'c{i}': np.array(col, dtype=object) for i, col in enumerate(columns)}
        con.register('_batch', frame)
        con.execute(f'INSERT INTO {table} SELECT * FROM _batch')
        con.unregister('_batch')
        batch.clear()


def contracts(con, a, tmp, progress):
    con.execute('''CREATE TABLE contracts(no VARCHAR,u VARCHAR,d INTEGER,method VARCHAR,
                   s BIGINT,notice VARCHAR,notice_ord VARCHAR,ord INTEGER)''')
    suppliers = {}  # Raw supplier IDs exist only here; disk uses run-local integer surrogates.
    batch = []
    for source in [a.base / 'opnstd.sqlite', a.base / 'opnstd-pre2010.sqlite']:
        if not source.exists():
            continue
        override = os.environ.get('KOREA_CONTRACTS_DB') if source.name == 'opnstd.sqlite' else None
        db = Path(override) if override else source
        if not a.sample and not override:
            db = Path(tmp) / source.name
            progress.update('copy ' + source.name, 0)
            with sqlite3.connect(f'file:{source}?mode=ro', uri=True) as src, sqlite3.connect(db) as dst:
                last = [0.0]
                def copied(status, remaining, total):
                    if time.monotonic() - last[0] > 20 or not remaining:
                        progress.update('copy ' + source.name, total - remaining, total)
                        last[0] = time.monotonic()
                src.backup(dst, pages=8192, progress=copied)
        with sqlite3.connect(f'file:{db}?mode=ro', uri=True) as src:
            query = '''SELECT cntrct_no,unty_no,signed,method,supplier_bizrno,notice_no,notice_ord,ord
                       FROM versions WHERE business_type='물품' '''
            args = ()
            if a.sample_year:
                query += ' AND signed>=? AND signed<?'
                args = (f'{a.sample_year}-01-01', f'{a.sample_year+1}-01-01')
            n, last = 0, time.monotonic()
            for no,u,signed,method,s,notice,notice_ord,order in p.limited(src.execute(query,args), a.sample):
                n += 1
                supplier = suppliers.setdefault(s, len(suppliers)+1) if s else None
                batch.append((no,ident(u),p.day(signed),method,supplier,ident(notice),ident(notice_ord).zfill(3),order or 0))
                if len(batch) >= 5000:
                    insert(con,'contracts',batch)
                if time.monotonic()-last > 20:
                    progress.update('contracts '+source.name,n,a.sample)
                    last = time.monotonic()
            insert(con,'contracts',batch)
            progress.update('contracts '+source.name,n,n)
    con.execute('''CREATE TABLE c AS SELECT * FROM contracts QUALIFY
                   row_number() OVER(PARTITION BY no ORDER BY ord,u,notice)=1''')
    con.execute('DROP TABLE contracts')
    # Ambiguous unified IDs are unknown rather than a many-to-many multiplication.
    con.execute('''CREATE TABLE unified AS SELECT u,min(no) no FROM c WHERE u!=''
                   GROUP BY u HAVING count(*)=1''')


def lines(con, a, progress):
    con.execute('''CREATE TABLE raw_lines(u VARCHAR,no VARCHAR,item VARCHAR,pos VARCHAR,
                   cls VARCHAR,price DOUBLE,qty DOUBLE,stamp VARCHAR,fingerprint VARCHAR)''')
    files = sorted((a.base/'contract-lines/Thng').glob('*/*.jsonl.gz'))
    fields = ['untyCntrctNo','dcsnCntrctNo','prdctIdntNo','prdctClsfcNo','krnPrdctNm',
              'cntrctDtlSno','cntrctDtlSeq','prdctSno','lineNo','lineSeq',
              'qtyUprcAmt','prdctQty','chgDt','rgstDt']
    # dcsnCntrctNo = the open-standard cntrct_no + a 2-character version suffix (99.9 % of contracts on sampled days);
    # untyCntrctNo uses another numbering than versions.unty_no, so it only groups versions of a line.
    projection = '''coalesce(trim(untyCntrctNo),''),
        CASE WHEN length(trim(dcsnCntrctNo))>2 THEN left(trim(dcsnCntrctNo),length(trim(dcsnCntrctNo))-2) ELSE '' END,
        coalesce(trim(prdctIdntNo),''),
        coalesce('p:'||coalesce(cntrctDtlSno,cntrctDtlSeq,prdctSno,lineNo,lineSeq),
                 'n:'||sha256(coalesce(krnPrdctNm,''))),coalesce(trim(prdctClsfcNo),''),
        CASE WHEN isfinite(try_cast(replace(qtyUprcAmt,',','') AS DOUBLE))
             AND try_cast(replace(qtyUprcAmt,',','') AS DOUBLE)>0
             THEN try_cast(replace(qtyUprcAmt,',','') AS DOUBLE) END,
        CASE WHEN isfinite(try_cast(replace(prdctQty,',','') AS DOUBLE))
             THEN try_cast(replace(prdctQty,',','') AS DOUBLE) END,
        coalesce(nullif(chgDt,''),rgstDt,''),
        sha256(concat_ws('|',dcsnCntrctNo,qtyUprcAmt,prdctQty,prdctClsfcNo))'''
    ingest(con,'raw_lines',files,fields,projection,a,progress,'goods lines')
    con.execute('''CREATE TABLE latest_lines AS SELECT * FROM raw_lines QUALIFY row_number() OVER
                   (PARTITION BY CASE WHEN u!='' THEN u ELSE no END,item,pos
                    ORDER BY stamp DESC,fingerprint DESC)=1''')
    con.execute('''CREATE TABLE linked AS SELECT l.*,cc.no contract_no
                   FROM latest_lines l LEFT JOIN c cc ON l.no=cc.no''')
    con.execute('''CREATE TABLE line AS SELECT l.contract_no no,l.item,l.cls,l.price,l.qty,
                   c.d,c.method,c.s,cast(year(DATE '0001-01-01'+(c.d-1)) AS INTEGER) yr
                   FROM linked l JOIN c ON l.contract_no=c.no WHERE c.d IS NOT NULL''')
    stats = dict(con.execute('''SELECT 'raw',count(*) FROM raw_lines UNION ALL
             SELECT 'latest',count(*) FROM latest_lines UNION ALL
             SELECT 'linked',count(*) FROM line UNION ALL
             SELECT 'unmatched',count(*) FROM linked WHERE contract_no IS NULL''').fetchall())
    con.execute('DROP TABLE raw_lines')
    return stats


def notices(con,a,progress):
    con.execute('''CREATE TABLE ann_raw(n VARCHAR,o VARCHAR,cls VARCHAR,qty DOUBLE,stamp VARCHAR,
                   fp VARCHAR,single_product BOOLEAN,has_qty BOOLEAN)''')
    fields = ['bidNtceNo','bidNtceOrd','dtilPrdctClsfcNo','prdctQty','chgDt','rgstDt','purchsObjPrdctList']
    projection = '''trim(bidNtceNo),lpad(coalesce(nullif(trim(bidNtceOrd),''),'000'),3,'0'),
        coalesce(trim(dtilPrdctClsfcNo),''),
        CASE WHEN isfinite(try_cast(replace(prdctQty,',','') AS DOUBLE))
             AND try_cast(replace(prdctQty,',','') AS DOUBLE)>0
             THEN try_cast(replace(prdctQty,',','') AS DOUBLE) END,
        coalesce(nullif(chgDt,''),rgstDt,''),sha256(concat_ws('|',dtilPrdctClsfcNo,prdctQty,purchsObjPrdctList)),
        coalesce(trim(purchsObjPrdctList),'')='' OR
        (starts_with(trim(purchsObjPrdctList),'[') AND ends_with(trim(purchsObjPrdctList),']')
         AND length(purchsObjPrdctList)-length(replace(purchsObjPrdctList,'[',''))=1
         AND length(purchsObjPrdctList)-length(replace(purchsObjPrdctList,']',''))=1),
        prdctQty IS NOT NULL'''
    ingest(con,'ann_raw',sorted((a.base/'bids/announcements/Thng').glob('*.jsonl.gz')),
           fields,projection,a,progress,'goods notices')
    con.execute('''CREATE TABLE ann AS SELECT * FROM ann_raw QUALIFY row_number() OVER
                   (PARTITION BY n,o ORDER BY stamp DESC,fp DESC)=1''')
    con.execute('DROP TABLE ann_raw')
    return con.execute('SELECT coalesce(bool_or(has_qty),false) FROM ann').fetchone()[0]


def measures(con, progress):
    progress.update('unit-price references and measures',0)
    competitive = ','.join("'"+x+"'" for x in sorted(p.COMPETITIVE))
    # Collapse equal-day competitive references to their median; only strictly earlier days qualify.
    con.execute(f'''CREATE TABLE own_ref AS SELECT item,s,d,median(price) price FROM line
                    WHERE method IN ({competitive}) AND price>0 AND item!='' AND s IS NOT NULL GROUP BY item,s,d''')
    con.execute(f'''CREATE TABLE any_ref AS SELECT item,d,median(price) price FROM line
                    WHERE method IN ({competitive}) AND price>0 AND item!='' GROUP BY item,d''')
    con.execute("""CREATE TABLE private AS SELECT * FROM line WHERE method='수의계약'
                   AND price>0 AND item!=''""")
    con.execute('''CREATE TABLE r4own AS SELECT l.no,avg(ln(l.price)-ln(r.price)) ratio,avg(l.d-r.d) lag_days
                   FROM private l ASOF LEFT JOIN own_ref r ON l.item=r.item AND l.s=r.s AND l.d>r.d GROUP BY l.no''')
    con.execute('''CREATE TABLE r4any AS SELECT l.no,avg(ln(l.price)-ln(r.price)) ratio,avg(l.d-r.d) lag_days
                   FROM private l ASOF LEFT JOIN any_ref r ON l.item=r.item AND l.d>r.d GROUP BY l.no''')
    con.execute("""CREATE TABLE yearly AS SELECT item,yr,median(price) price FROM line
                   WHERE price>0 AND item!='' GROUP BY item,yr""")
    con.execute('''CREATE TABLE r5 AS SELECT l.no,stddev_pop(ln(l.price)-ln(y.price)) sd,
                   avg(ln(l.price)-ln(y.price)) mean FROM line l JOIN yearly y USING(item,yr)
                   WHERE l.price>0 GROUP BY l.no HAVING count(*)>=2''')
    # Contract sum only when all awarded lines identify one item/class and every quantity is known.
    # Class prefixes bridge the 8-digit contract class and 10-digit detailed notice class.
    con.execute('''CREATE TABLE quantities AS SELECT no,min(cls) cls,sum(qty) qty FROM line
                   GROUP BY no HAVING count(DISTINCT item)=1 AND min(item)!=''
                   AND count(DISTINCT cls)=1 AND min(cls)!='' AND count(qty)=count(*) AND min(qty)>=0''')
    con.execute('DROP TABLE own_ref; DROP TABLE any_ref; DROP TABLE private; DROP TABLE yearly')
    # Staged (the one-statement join ran out of memory on the full data, 2026-11-14).
    con.execute('''CREATE TABLE q8 AS SELECT q.no,q.cls,q.qty,c.notice,c.notice_ord FROM quantities q JOIN c USING(no)
                   WHERE length(q.cls)=8 AND c.notice!='' ''')
    con.execute('''CREATE TABLE ann10 AS SELECT n,o,left(cls,8) cls,qty FROM ann
                   WHERE qty>0 AND single_product AND length(cls)=10 AND n IN (SELECT DISTINCT notice FROM q8)''')
    print('r16 inputs: '+', '.join(f'{t} {con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]}'
                                   for t in ('line', 'c', 'quantities', 'ann', 'q8', 'ann10')), flush=True)
    con.execute('''CREATE TABLE r16 AS SELECT q.no,q.qty/a.qty ratio FROM q8 q
                   JOIN ann10 a ON q.notice=a.n AND q.notice_ord=a.o AND q.cls=a.cls''')
    con.execute('''CREATE TABLE result AS SELECT c.no,o.ratio own_ratio,o.lag_days own_days,
                   a.ratio any_ratio,a.lag_days any_days,r5.sd,r5.mean,r16.ratio qty_ratio FROM c
                   LEFT JOIN r4own o USING(no) LEFT JOIN r4any a USING(no)
                   LEFT JOIN r5 USING(no) LEFT JOIN r16 USING(no)''')
    progress.update('unit-price references and measures',1,1)


def frozen_rate(path,out,sample):
    """Use existing holdout chooser (same CV as p.rate), never design ranges on fold 0."""
    h = p.load_module('line_holdout','korea-pattern-holdout.py')
    names, rows = h.read(path)
    design = [r for r in rows if h.fold(r)!=0]
    holdout = [r for r in rows if h.fold(r)==0]
    results = {}
    for name in names:
        got = h.choose([r for r in design if r['checks'][name] is not None],name)
        known = [r for r in holdout if r['checks'][name] is not None]
        result = dict(known_design=sum(r['checks'][name] is not None for r in design),
                      holdout_labelled=sum('combined' in r['groups'] for r in known),
                      holdout_comparison=sum('comparison' in r['groups'] for r in known))
        if isinstance(got,str):
            result.update(reason=got,design_accepted=False)
        else:
            lo,hi,accepted,gain,se = got
            rated = h.curves.rated(known,name,[('chosen',lo,hi)])[0] if result['holdout_labelled'] and result['holdout_comparison'] else {}
            if not accepted and rated:
                rated.update(decision_points=0.0,decision='no points (range not accepted)')
            result.update(design_interval=[lo,hi],design_accepted=accepted,design_gain=gain,design_gain_se=se,holdout=rated)
        results[name] = result
        print(f"{name}: design known={result['known_design']}; holdout labelled={result['holdout_labelled']}, comparison={result['holdout_comparison']}; accepted={result.get('design_accepted')}",flush=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(dict(sample=sample,history_scope='partial' if sample else 'all available',measures=results),indent=1,default=float)+'\n')


def main():
    parser = p.parser(__doc__)
    a = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    for path in [a.out,a.rate,a.status,a.temp]:
        if path and (path.resolve()==root or root in path.resolve().parents):
            parser.error('outputs and spill must be outside the repository')
    progress = p.Progress(a.status or a.out.with_suffix('.status.json'))
    try:
        with p.workspace(a) as tmp:
            meta = p.connect(Path(tmp)/'metadata.sqlite')
            p.metadata(meta,a.rows)
            meta.execute("UPDATE meta SET supplier=''")
            if a.sample_year:
                meta.execute('DELETE FROM meta WHERE year!=?',(str(a.sample_year),))
            con = duckdb.connect(str(Path(tmp)/'lines.duckdb'))
            con.execute("SET memory_limit='4GB'")
            con.execute('SET threads=1')  # 2 threads ran out of memory in the full run (2026-11-14)
            con.execute('SET preserve_insertion_order=false')
            con.execute('SET temp_directory=?',[str(Path(tmp)/'duck-spill')])
            contracts(con,a,tmp,progress)
            stats = lines(con,a,progress)
            has_field = notices(con,a,progress)
            measures(con,progress)
            coverage = dict(zip(MEASURES,con.execute('SELECT '+','.join(f'count({x})' for x in ['own_ratio','own_days','any_ratio','any_days','sd','mean','qty_ratio'])+' FROM result').fetchone()))
            meta.execute('CREATE TABLE result(no TEXT PRIMARY KEY,a REAL,b REAL,c REAL,d REAL,e REAL,f REAL,g REAL)')
            cursor = con.execute('SELECT * FROM result')
            while batch := cursor.fetchmany(5000):
                meta.executemany('INSERT INTO result VALUES (?,?,?,?,?,?,?,?)',batch)
            meta.commit()
            def get(row):
                values = meta.execute('SELECT a,b,c,d,e,f,g FROM result WHERE no=?',(row[0],)).fetchone()
                return dict(zip(MEASURES,values)) if values else None
            n = p.write_rows(meta,a,MEASURES,[],get)
            con.close()
            meta.close()
        summary = dict(sample=bool(a.sample),lines=stats,source_contract_coverage=coverage,
                       quantity_field='prdctQty' if has_field else 'no field')
        a.out.with_suffix('.summary.json').write_text(json.dumps(summary,indent=1)+'\n')
        print(json.dumps(summary),flush=True)
        if a.rate:
            frozen_rate(a.out,a.rate,bool(a.sample))
        progress.update('done',n,n)
    except Exception as exc:
        progress.update('failed',0,error=type(exc).__name__)
        import traceback
        print('failed: '+type(exc).__name__+' (message suppressed: may hold source values)\n'
              +''.join(traceback.format_tb(exc.__traceback__)),file=sys.stderr)
        sys.exit(1)


if __name__=='__main__':
    main()
