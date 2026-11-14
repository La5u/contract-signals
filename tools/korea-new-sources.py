#!/usr/bin/env python3
"""Research only: offline Korean contract, advance-specification, objection and plan tables.

Reads completed gzip JSONL files listed in contract-info/done.tsv and
prespec/<op>/done.tsv under ~/.cache/contract-signals/korea. No network and no
source-cache mutations. Missing manifests mean no completed files for that op.
Only selected fields enter SQLite. Names and contacts of officials, objection writers and CEOs are kept as link
columns (owner 2026-11-04: useful as links; private cache, never published); free-text remarks, opinions and
specifications are not read.

contracts, specs, objections, plans (or all, the default) each atomically rebuild
their own tables and meta row in --db (default korea/new-sources.sqlite).
Streams rows in batches of 5,000 with disk-backed SQLite staging and bounded
page caches. Contracts/specs keep the latest chgDt, comparing full timestamps;
plans also prefer the latest chgDt. Ties keep the last encountered row, together
with its members/links. Missing contract/spec keys are skipped; keyless plans
use SHA1 of canonical JSON with personal and excluded free-text fields removed.
Dates are YYYY-MM-DD; spec/objection datetime fields retain their time component.
Printed coverage uses input rows; distinct keys and link counts describe output.
For objections, link coverage means a nonempty spec_no; link rows are zero.

  python3 tools/korea-new-sources.py [all|contracts|specs|objections|plans]
  python3 tools/korea-new-sources.py all --limit 5 --db /tmp/korea-sources.sqlite
--limit caps completed files per kind/op, including empty files.
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASE = Path.home() / '.cache/contract-signals/korea'
KINDS = ('Thng', 'Servc', 'Cnstwk', 'Frgcpt')
BATCH = 5000
PERSONAL = re.compile(r'ofclNm|OfclNm|mkrNm|Tel|tel|Email|email|Fax|fax|Ceo|ceo')
FREE_TEXT = {'opninCntnts', 'opninTitl', 'rmrkCntnts', 'specCntnts', 'usgCntnts'}
SCHEMAS = {
    'contracts': '''unty TEXT PRIMARY KEY, kind TEXT, contract_no TEXT, notice TEXT,
        notice_ord TEXT, buyer TEXT, signed TEXT, registered TEXT, changed TEXT,
        amount INTEGER, this_amount INTEGER, method TEXT, long_term TEXT, class_no TEXT,
        start TEXT, done_this TEXT, done_total TEXT, period_text TEXT, period_days INTEGER,
        change_order INTEGER, delay_rate REAL, price_change_basis TEXT, members INTEGER,
        dept TEXT, officer TEXT, officer_tel TEXT''',
    'specs': '''spec_no TEXT PRIMARY KEY, kind TEXT, ref_no TEXT, buyer_name TEXT,
        demand_name TEXT, budget INTEGER, posted TEXT, comment_close TEXT,
        delivery_limit TEXT, delivery_days INTEGER, registered TEXT, changed TEXT,
        class_name TEXT, sw TEXT, officer TEXT, officer_tel TEXT''',
    'objections': '''spec_no TEXT NOT NULL, opinion_no TEXT NOT NULL, reply_no TEXT NOT NULL,
        firm TEXT, entered TEXT, kind TEXT, writer TEXT, writer_tel TEXT, writer_email TEXT,
        UNIQUE(spec_no, opinion_no, reply_no, kind)''',
    'plans': '''plan_no TEXT PRIMARY KEY, kind TEXT, year TEXT, month TEXT, buyer TEXT,
        buyer_name TEXT, method TEXT, procurement TEXT, amount INTEGER, class_no TEXT,
        noticed TEXT, changed TEXT, notice_flag TEXT, dept TEXT, officer TEXT, officer_tel TEXT''',
}
CHILDREN = {
    'contracts': ('contract_members', 'unty TEXT, seq TEXT, role TEXT, kind TEXT, bizno TEXT, share REAL, firm TEXT, ceo TEXT',
                  'CREATE INDEX contract_members_bizno ON contract_members(bizno)'),
    'specs': ('spec_notices', 'spec_no TEXT, notice TEXT, ord TEXT',
              'CREATE INDEX spec_notices_notice ON spec_notices(notice)'),
    'plans': ('plan_notices', 'plan_no TEXT, notice TEXT, ord TEXT',
              'CREATE INDEX plan_notices_notice ON plan_notices(notice)'),
}


def text(value):
    return str(value).strip() if value is not None else ''


def notice_key(s):
    s = text(s)
    if re.fullmatch(r'R\d\dBK\d{8}\d*', s, flags=re.ASCII):
        return s[:13], s[13:]
    if re.fullmatch(r'\d{11,}', s, flags=re.ASCII):
        return s[:11], s[11:]
    return None, None


def notice_links(value):
    return [k for s in re.split(r'[,\s]+', text(value)) if (k := notice_key(s))[0]]


def number(value, integer=False):
    try:
        n = Decimal(text(value).replace(',', ''))
        if not n.is_finite():
            return None
        if integer:
            n = n.to_integral_value()   # a few amounts carry fractions (698.88): rounded, not dropped
            return int(n) if -(2**63) <= n < 2**63 else None
        out = float(n)
        return out if math.isfinite(out) else None
    except (InvalidOperation, ValueError, OverflowError):
        return None


def stamp(value, date_only=False):
    s = text(value)
    if not s:
        return None
    # API dumps include compact dates as well as ISO datetimes.
    if re.fullmatch(r'\d{8}', s):
        s = f'{s[:4]}-{s[4:6]}-{s[6:]}'
    try:
        d = dt.datetime.fromisoformat(s)
        return d.date().isoformat() if date_only else d.isoformat(sep=' ')
    except ValueError:
        return None


def day(value):
    return stamp(value, date_only=True)


def period_days(value):
    counts = re.findall(r'(?<![\d.,+-])(\d[\d,]*)\s*일', text(value))
    return number(counts[0], integer=True) if len(counts) == 1 else None


def members(value):
    out = []
    for part in re.findall(r'\[([^\]]*)\]', text(value)):
        fields = part.split('^')
        if len(fields) < 6:
            continue
        # Field 5 is the CEO (kept as a link column, never read as the share).
        share = next((number(x) for x in fields[5:-1]
                      if re.fullmatch(r'\d+(\.\d+)?', x or '')), None)
        out.append((*fields[:3], re.sub(r'\D', '', fields[-1]), share, fields[3] or None, fields[4] or None))
    return out


def nonpersonal(value):
    if isinstance(value, dict):
        return {k: nonpersonal(v) for k, v in value.items()
                if not PERSONAL.search(k) and k not in FREE_TEXT and k != 'corpList'}
    if isinstance(value, list):
        return [nonpersonal(v) for v in value]
    return value


def transform(source, r, kind):
    g = lambda key: text(r.get(key)) or None
    changed = stamp(g('chgDt')) or ''
    if source == 'contracts':
        key = g('untyCntrctNo')
        m = members(g('corpList'))
        n, o = notice_key(g('ntceNo'))
        order = re.search(r'(?:[?&])ctrtChgOrd=(\d+)(?=&|#|$)', g('cntrctDtlInfoUrl') or '')
        row = (key, kind, g('dcsnCntrctNo'), n, o, g('cntrctInsttCd'), day(g('cntrctCnclsDate')),
               day(g('cntrctDate')) or day(g('rgstDt')), day(g('chgDt')),
               number(g('totCntrctAmt'), True), number(g('thtmCntrctAmt'), True),
               g('cntrctCnclsMthdNm'), g('lngtrmCtnuDivNm'), g('pubPrcrmntClsfcNo'),
               day(g('cbgnDate') if kind == 'Cnstwk' else g('wbgnDate') if kind == 'Servc' else None),
               day(g('thtmCcmpltDate') or g('thtmScmpltDate')),
               day(g('ttalCcmpltDate') or g('ttalScmpltDate')), g('cntrctPrd'),
               period_days(g('cntrctPrd')), number(order[1], True) if order else None,
               number(g('dfrcmpnstRt')), g('prcesChangeAplBssNm'), len(m),
               g('cntrctInsttChrgDeptNm'), g('cntrctInsttOfclNm'), g('cntrctInsttOfclTelNo'))
        return row, m, changed, bool(n)
    if source == 'specs':
        links = notice_links(g('bidNtceNoList'))
        row = (g('bfSpecRgstNo'), kind, g('refNo'), g('orderInsttNm'), g('rlDminsttNm'),
               number(g('asignBdgtAmt'), True), stamp(g('rcptDt')), stamp(g('opninRgstClseDt')),
               stamp(g('dlvrTmlmtDt')), number(g('dlvrDaynum'), True), stamp(g('rgstDt')),
               stamp(g('chgDt')), g('prdctClsfcNoNm'), g('swBizObjYn'), g('ofclNm'), g('ofclTelNo'))
        return row, links, changed, bool(links)
    if source == 'objections':
        row = (g('bfSpecRgstNo'), g('opninNo') or '', g('rplyNo') or '0', g('mkngCorpNm'),   # reply 0 = the objection, 1+ = replies
               stamp(g('inptDt')), kind, g('mkrNm'), g('mkrTel'), g('mkrEmail'))
        return row, [], stamp(g('inptDt')) or '', bool(row[0])
    key = g('orderPlanUntyNo')
    if not key:
        clean = json.dumps(nonpersonal(r), sort_keys=True, ensure_ascii=False, separators=(',', ':'))
        key = 'nokey:' + hashlib.sha1(clean.encode('utf-8')).hexdigest()
    links = notice_links(g('bidNtceNoList'))
    row = (key, kind, g('orderYear'), g('orderMnth'), g('orderInsttCd'), g('orderInsttNm'),
           g('cntrctMthdNm'), g('prcrmntMethd'), number(g('sumOrderAmt'), True),
           g('dtilPrdctClsfcNo') or g('prdctClsfcNo'), day(g('nticeDt')), day(g('chgDt')),
           g('ntceNticeYn'), g('deptNm'), g('ofclNm'), g('telNo'))
    return row, links, changed, bool(links)


def completed_files(source, limit):
    for kind in KINDS:
        folder = BASE / 'contract-info' if source == 'contracts' else BASE / 'prespec' / (
            {'specs': 'spec', 'objections': 'objection', 'plans': 'plan'}[source] + '-' + kind)
        manifest = folder / 'done.tsv'
        if not manifest.exists():
            continue
        seen, count = set(), 0
        with manifest.open(encoding='utf-8') as f:
            end = manifest.stat().st_size
            while f.tell() < end:
                line = f.readline()
                # Do not consume a concurrently appended partial line.
                if not line.endswith('\n') or f.tell() > end:
                    break
                fields = line.rstrip('\n').split('\t')
                if len(fields) != 2:
                    continue
                if source == 'contracts':
                    if fields[0] != kind or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', fields[1]):
                        continue
                    window = fields[1]
                    path = folder / kind / window[:4] / (window + '.jsonl.gz')
                else:
                    window = fields[0]
                    if not re.fullmatch(r'\d{6}', window):
                        continue
                    path = folder / (window + '.jsonl.gz')
                if window in seen:
                    continue
                if limit is not None and count >= limit:
                    break
                seen.add(window)
                count += 1
                yield kind, path


def build(db, source, limit):
    stats = Counter()
    with db:  # Explicit BEGIN includes DDL in the same rollback boundary.
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS meta (source TEXT PRIMARY KEY, files INTEGER, rows INTEGER, built_at TEXT)')
        db.execute(f'DROP TABLE IF EXISTS {source}')
        db.execute(f'CREATE TABLE {source} ({SCHEMAS[source]})')
        columns = [r[1] for r in db.execute(f'PRAGMA table_info({source})')]
        child = CHILDREN.get(source)
        if child:
            db.execute(f'DROP TABLE IF EXISTS {child[0]}')
            db.execute(f'CREATE TABLE {child[0]} ({child[1]})')
        db.execute('DROP TABLE IF EXISTS temp.stage')
        db.execute(f'CREATE TEMP TABLE stage (_changed TEXT, _children TEXT, {SCHEMAS[source]})')
        conflict = 'spec_no, opinion_no, reply_no, kind' if source == 'objections' else columns[0]
        assignments = ', '.join(f'{c}=excluded.{c}' for c in columns + ['_changed', '_children'])
        sql = (f'INSERT INTO stage ({", ".join(columns + ["_changed", "_children"])}) '
               f'VALUES ({",".join("?" for _ in range(len(columns) + 2))}) '
               f'ON CONFLICT({conflict}) DO UPDATE SET {assignments} '
               'WHERE excluded._changed >= stage._changed')
        batch = []
        for kind, path in completed_files(source, limit):
            stats['files'] += 1
            with gzip.open(path, 'rt', encoding='utf-8') as f:
                for line in f:
                    r = json.loads(line)
                    stats['rows'] += 1
                    row, children, changed, linked = transform(source, r, kind)
                    stats['linked'] += linked
                    if source == 'contracts':
                        stats['period'] += row[18] is not None
                        stats['change'] += (row[19] or 0) > 0
                    if not row[0]:
                        stats['missing_key'] += 1
                        continue
                    stats['nokey'] += source == 'plans' and row[0].startswith('nokey:')
                    batch.append((*row, changed, json.dumps(children, ensure_ascii=False)))
                    if len(batch) >= BATCH:
                        db.executemany(sql, batch)
                        batch.clear()
        db.executemany(sql, batch)
        batch.clear()
        db.execute(f'INSERT INTO {source} SELECT {", ".join(columns)} FROM stage')
        if child:
            for key, packed in db.execute(f'SELECT {columns[0]}, _children FROM stage'):
                for values in json.loads(packed):
                    batch.append((key, *values))
                    if len(batch) >= BATCH:
                        db.executemany(f'INSERT INTO {child[0]} VALUES ({",".join("?" for _ in batch[0])})', batch)
                        batch.clear()
            if batch:
                db.executemany(f'INSERT INTO {child[0]} VALUES ({",".join("?" for _ in batch[0])})', batch)
            db.execute(child[2])
            stats['links'] = db.execute(f'SELECT count(*) FROM {child[0]}').fetchone()[0] if source != 'contracts' else 0
        if source == 'contracts':
            db.execute('CREATE INDEX contracts_notice ON contracts(notice)')
            stats['links'] = db.execute('SELECT count(*) FROM contracts WHERE notice IS NOT NULL').fetchone()[0]
        if source == 'objections':
            db.execute('CREATE INDEX objections_spec_no ON objections(spec_no)')
        stats['distinct'] = db.execute(f'SELECT count(*) FROM {source}').fetchone()[0]
        db.execute('DROP TABLE temp.stage')
        db.execute('INSERT OR REPLACE INTO meta VALUES (?, ?, ?, ?)',
                   (source, stats['files'], stats['rows'], dt.datetime.now(dt.timezone.utc).isoformat()))
    share = lambda key: f'{stats[key] / stats["rows"]:.2%}' if stats['rows'] else 'n/a'
    extra = f', period_days={share("period")}, change_order>0={share("change")}' if source == 'contracts' else ''
    print(f'{source}: files={stats["files"]}, rows={stats["rows"]}, distinct_keys={stats["distinct"]}, '
          f'link_rows={stats["links"]}, rows_with_link={share("linked")}{extra}', flush=True)
    if stats['missing_key'] or stats['nokey']:
        print(f'  skipped_missing_key={stats["missing_key"]}, keyless_plan_rows={stats["nokey"]}', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('command', nargs='?', choices=(*SCHEMAS, 'all'), default='all')
    p.add_argument('--db', type=Path, default=BASE / 'new-sources.sqlite')
    p.add_argument('--limit', type=int, help='completed files per kind/op (including empty files)')
    args = p.parse_args()
    if args.limit is not None and args.limit < 0:
        p.error('--limit must be nonnegative')
    args.db = args.db.expanduser()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(args.db)
    try:
        db.execute('PRAGMA temp_store=FILE')
        db.execute('PRAGMA cache_size=-8192')
        db.execute('PRAGMA temp.cache_size=-8192')
        for source in SCHEMAS if args.command == 'all' else (args.command,):
            build(db, source, args.limit)
    finally:
        db.close()


if __name__ == '__main__':
    main()
