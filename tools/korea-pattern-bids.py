#!/usr/bin/env python3
"""Raw Korean R2/R3/R5b/R10 measures; existing export labels, disk-backed sequential inputs.

Numeric output is per contract, empty = unknown. No deciles, threshold statuses, fixed day
windows or minimum history sizes. --sample bounds version records, announcement records and
bid records separately; sample histories are explicitly partial. See korea-pattern-checks.py.
"""
import gzip
import itertools
import json
import sqlite3
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location('patterns',Path(__file__).with_name('korea-pattern-checks.py'))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
MEASURES = ['R2 estimate change pct','R3 winner rate pct','R3 buyer prior mean winner rate pct',
            'R10 lowest pair gap pct','R5b prior pair repeats count',
            'R5b nearest prior ratio gap pp','R5b earlier pair distance days']
TYPES = ('goods','services','works','foreign')


def contracts(con,a,progress):
    con.execute('CREATE TABLE contract(no TEXT PRIMARY KEY,ord INT,notice TEXT,s TEXT)')
    want = {r[0] for r in con.execute('SELECT id FROM meta')}
    for db in [a.base/'opnstd.sqlite',a.base/'opnstd-pre2010.sqlite']:
        if not db.exists():
            continue
        with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as src:
            n = 0
            query = 'SELECT cntrct_no,ord,notice_no,supplier_bizrno FROM versions'
            args = ()
            if a.sample_year:
                query += ' WHERE signed>=? AND signed<?'
                args = (f'{a.sample_year}-01-01',f'{a.sample_year+1}-01-01')
            for no,o,notice,s in p.limited(src.execute(query,args),a.sample):
                n += 1
                if n % 100000 == 0:
                    con.commit()
                    progress.update('contract notices '+db.name,n,a.sample)
                if no in want:
                    con.execute('''INSERT INTO contract VALUES (?,?,?,?) ON CONFLICT(no) DO UPDATE
                         SET ord=excluded.ord,notice=excluded.notice,s=excluded.s WHERE excluded.ord<contract.ord''',
                                (no,o or 0,(notice or '').strip(),s))
            con.commit()
            progress.update('contract notices '+db.name,n,a.sample)


def announcements(con,a,progress):
    con.execute('CREATE TABLE ann(n TEXT PRIMARY KEY,o TEXT,price REAL,prev TEXT,office TEXT)')
    n = 0
    for f in sorted((a.base/'bids/announcements').glob('*/*.jsonl.gz')):
        if a.sample_year and f.name[:4]!=str(a.sample_year):
            continue
        if a.sample and n>=a.sample:
            break
        with gzip.open(f,'rt',encoding='utf-8') as src:
            for line in p.limited(src,a.sample-n if a.sample else None):
                n += 1
                if n % 100000 == 0:
                    con.commit()
                    progress.update('announcements',n,a.sample)
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get('bidNtceNo'):
                    con.execute('''INSERT INTO ann VALUES (?,?,?,?,?) ON CONFLICT(n) DO UPDATE
                         SET o=excluded.o,price=excluded.price,prev=excluded.prev,office=excluded.office
                         WHERE excluded.o>=ann.o''',
                                (r['bidNtceNo'],r.get('bidNtceOrd') or '000',p.number(r.get('presmptPrce')),
                                 (r.get('befBidBbancNo') or '').strip(),r.get('ntceInsttCd')))
        con.commit()
    progress.update('announcements',n,a.sample)


def openings(con,a,progress):
    con.executescript('''CREATE TABLE raw(n TEXT,o TEXT,d INT,office TEXT,s TEXT,amount REAL,win INT,rate REAL,
          PRIMARY KEY(n,o,s,amount));
       CREATE TABLE op(n TEXT,o TEXT,d INT,office TEXT,winner TEXT,wa REAL,rate REAL,gap REAL,PRIMARY KEY(n,o));
       CREATE TABLE pair(n TEXT,o TEXT,d INT,office TEXT,winner TEXT,loser TEXT,ratio REAL);''')
    needed = {r[0] for r in con.execute("SELECT notice FROM contract WHERE notice!=''")}
    offices = {r[0] for r in con.execute('SELECT DISTINCT office FROM ann WHERE n IN (SELECT notice FROM contract)') if r[0]}
    con.execute('CREATE TABLE history_office(office TEXT PRIMARY KEY)')
    con.executemany('INSERT INTO history_office VALUES (?)',((b,) for b in offices))
    n = 0
    for typ in TYPES:
        for f in sorted((a.base/'bids/bids'/typ).glob('*.jsonl.gz')):
            if a.sample_year and f.name[:4]!=str(a.sample_year):
                continue
            if a.sample and n>=a.sample:
                break
            with gzip.open(f,'rt',encoding='utf-8') as src:
                for line in p.limited(src,a.sample-n if a.sample else None):
                    n += 1
                    if n % 100000 == 0:
                        con.commit()
                        progress.update('bid records '+typ,n,a.sample)
                    try:
                        r = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    notice,office = r.get('bidNtceNo'),r.get('ntceInsttCd')
                    if notice not in needed and office not in offices:
                        continue
                    amount = p.number(r.get('bidprcAmt'))
                    if amount is not None and amount>0:
                        con.execute('INSERT OR IGNORE INTO raw VALUES (?,?,?,?,?,?,?,?)',
                                    (notice,r.get('bidNtceOrd') or '000',p.day(r.get('opengDate')),office,
                                     r.get('bidprcCorpBizrno') or '',amount,r.get('sucsfYn')=='Y',p.number(r.get('bidprcRt'))))
            con.commit()
        progress.update('bid records '+typ,n,a.sample)
    # Sorting spills to --temp. A single opening is the only in-memory bid group.
    for (notice,o), group in itertools.groupby(con.execute('SELECT * FROM raw ORDER BY n,o'),lambda x:x[:2]):
        rows = list(group)
        winner = next((r for r in rows if r[6]),None)
        bids = sorted(r[5] for r in rows)
        gap = 100*(bids[1]/bids[0]-1) if len(bids)>1 else None  # two values mathematically required
        d,office = rows[0][2:4]
        con.execute('INSERT INTO op VALUES (?,?,?,?,?,?,?,?)',
                    (notice,o,d,office,winner[4] if winner else None,winner[5] if winner else None,winner[7] if winner else None,gap))
        if winner and winner[4] and d:
            # One pair encounter per opening, even if a bidder has multiple bid records.
            losing = {}
            for r in rows:
                if r[4] and r[4]!=winner[4]:
                    losing[r[4]] = min(losing.get(r[4],r[5]),r[5])
            con.executemany('INSERT INTO pair VALUES (?,?,?,?,?,?,?)',
                            ((notice,o,d,office,winner[4],loser,amount/winner[5]) for loser,amount in losing.items()))
    con.executescript('''CREATE INDEX op_office ON op(office,d); CREATE INDEX pair_key ON pair(office,winner,loser,d);
         CREATE INDEX pair_opening ON pair(n,o); DROP TABLE raw;''')
    con.commit()


def measures(con,row):
    c = con.execute('SELECT notice,s FROM contract WHERE no=?',(row[0],)).fetchone()
    if c is None:
        return None
    notice,supplier = c
    out = dict.fromkeys(MEASURES)
    ann = con.execute('SELECT a.price,b.price FROM ann a LEFT JOIN ann b ON b.n=a.prev WHERE a.n=?',(notice,)).fetchone()
    if ann and ann[0] is not None and ann[1] and ann[1]>0:
        out[MEASURES[0]] = 100*(ann[0]/ann[1]-1)
    # Same opening choice as the previous checker: matching supplier, else latest winner.
    op = con.execute('SELECT * FROM op WHERE n=? AND winner IS NOT NULL ORDER BY (winner=?) DESC,o DESC LIMIT 1',
                     (notice,supplier)).fetchone()
    if op is None:
        # Gap needs no winner; it is still meaningful for a failed opening.
        op = con.execute('SELECT * FROM op WHERE n=? ORDER BY o DESC LIMIT 1',(notice,)).fetchone()
    if not op:
        return out
    n,o,d,office,winner,wa,rate,gap = op
    out[MEASURES[1]],out[MEASURES[3]] = rate,gap
    history_known = bool(office and con.execute('SELECT 1 FROM history_office WHERE office=?',(office,)).fetchone())
    if d and history_known:
        out[MEASURES[2]] = p.scalar(con,'SELECT AVG(rate) FROM op WHERE office=? AND d<? AND winner IS NOT NULL',(office,d))
    gaps,distances,counts = [],[],[]
    if d and history_known and winner:
        for loser,ratio in con.execute('SELECT loser,ratio FROM pair WHERE n=? AND o=?',(n,o)):
            count,gap,days = con.execute('''SELECT COUNT(*),MIN(ABS(ratio-?))*100,MIN(?-d)
                    FROM pair WHERE office=? AND winner=? AND loser=? AND d<?''',
                                        (ratio,d,office,winner,loser,d)).fetchone()
            counts.append(count)
            if gap is not None:
                gaps.append(gap)
                distances.append(days)
    # Zero repeats is observed absence within the available history, never a missing bid list.
    if counts:
        out[MEASURES[4]] = max(counts)
    out[MEASURES[5]] = min(gaps) if gaps else None
    out[MEASURES[6]] = min(distances) if distances else None
    return out


def main():
    a = p.parser(__doc__).parse_args()
    progress = p.Progress(a.status or a.out.with_suffix('.status.json'))
    try:
        with p.workspace(a) as tmp:
            con = p.connect(Path(tmp)/'bids.sqlite')
            p.metadata(con,a.rows)
            if a.sample_year:
                con.execute('DELETE FROM meta WHERE year!=?',(str(a.sample_year),))
            contracts(con,a,progress)
            announcements(con,a,progress)
            openings(con,a,progress)
            n = p.write_rows(con,a,MEASURES,[],lambda row:measures(con,row))
            con.close()
        if a.rate:
            p.rate(a.out,a.rate,bool(a.sample))
        progress.update('done',n,n)
    except Exception as exc:
        progress.update('failed',0,error=type(exc).__name__)
        raise


if __name__ == '__main__':
    main()
