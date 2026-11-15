#!/usr/bin/env python3
"""Research-only investigator patterns; reuse Romania's exact labels and rating.

--out is a filename stem (writes .md and .json). --sample N retains at most N
candidate contracts per available year. Source files are scanned sequentially.
Sampling truncates history and is a smoke test, never a calibration result.
"""
import sys
sys.dont_write_bytecode = True

import argparse
import ast
import contextlib
import csv
import datetime as dt
import importlib.util
import inspect
import io
import itertools
import math
import tempfile
import json
import re
import resource
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULE = 'weighted by appeal outcome, all procedures (decision rule, amendment 2026-10-20)'
# Keys are stable output measure IDs; numbers below identify investigator rows.
MEASURES = {
    'P03-RATIO': (3, 'award / estimate', '%'),
    'P03-BUYER-GAP': (3, 'buyer mean absolute distance from estimate', 'percentage points'),
    'P07-YEARS': (7, 'consecutive observed direct-award pair years ending in current year', 'years'),
    'P09-TRANSITION': (9, 'competitive to direct at latest earlier matching service', 'binary'),
    'P09-OFFER-DROP': (9, 'earlier offers minus current offers', 'offers'),
    'P09-DAYS': (9, 'days since latest earlier matching service', 'days'),
    'P17-DAYS': (17, 'days since latest earlier category-compatible design', 'days'),
    'P17-WORDS': (17, 'shared substantive title words with that design', 'words'),
    'P20-REVERSED': (20, 'signature or award before initiation publication', 'binary'),
    'P22-MISSING': (22, 'buyer distinct awards missing procedure, offers or amount', '%'),
    # Matrix cells (2026-11-15); row 0 = cross-country matrix concept, not an investigator row.
    'M-OFFERS': (0, 'offers received, competitive procedures (two or three bids / single offer)', 'offers'),
    'M-RESTRICTED': (0, 'restricted or invited procedure (licitatie restransa, invitatie de participare, cerere de oferta)', 'binary'),
    'M-NOTICE-DAYS': (0, 'days from participation notice to award notice, competitive procedures (short tender period)', 'days'),
    'M-SIGN-GAP': (0, 'days from signature to award-notice publication (fast signature after award)', 'days'),
    'M-SPLIT': (0, 'other direct awards, same buyer, winner and CPV group, in the 365 days before (split contracts)', 'count'),
    'M-ROUND-AMOUNT': (0, 'trailing zeros of the integer contract amount in RON (round amount, A3/A4)', 'zeros'),
    'M-ROUND-EST': (0, 'trailing zeros of the integer estimate in RON (round budget, A5/A6)', 'zeros'),
    'M-BENFORD': (0, "winner's first-digit mean absolute deviation from Benford over its distinct contracts in the cohort (A7)", 'MAD'),
    'M-THRESHOLD': (0, 'amount / largest amount of the same buyer, year and value-capped procedure (procedura simplificata, cerere de oferta, direct purchase)', 'ratio'),
    'M-INDIVIDUAL': (0, 'winner identified by a 13-digit personal number (individual supplier)', 'binary'),
}

MISSING = {
    1: 'Failed/cancelled round status, links between rounds and losing/rejected bidder IDs/prices absent.',
    2: 'Estimate exists, but failed-round status and linked rounds with unchanged scope absent.',
    4: 'Item quantities/unit prices and contract duration absent; total values cannot establish a premium.',
    5: 'Priced line items and independent losing bids absent.',
    6: 'Linked amendments with original/revised amounts and effective dates absent.',
    8: 'No-other-supplier legal reason absent (procedure type alone is insufficient).',
    10: 'Amounts of losing bids absent; offers is only a count.',
    11: 'Losing bidder IDs and bid histories absent; exports list winners only.',
    12: 'Single offers exist, but tender specifications/restrictive qualification clauses absent.',
    13: 'Supplier incorporation date, employment, revenue and reference-job value absent.',
    14: 'Exclusion start/end dates and payment transactions absent; Council decisions are not an exclusion register.',
    15: 'All bid amounts and disqualification decisions absent.',
    16: 'Tendered/awarded item quantities and item-level bid outcomes absent.',
    18: 'Subcontractor IDs/addresses and reverse contract links absent; Subcontractat is only a flag.',
    19: 'Co-bidder IDs/contact records absent; CastigatorAdresa identifies only the winner.',
    21: 'Lot-linked upheld procurement complaint outcome absent; cartel/court labels are different outcomes.',
}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Quiet:
    """Discard legacy diagnostics, including potentially identifying strings."""
    def write(self, value):
        return len(value)

    def flush(self):
        pass


def load_universe(ro, sample):
    """Execute the existing main, without copying its matching/label logic.

    There is no public universe-returning function. Adapt its AST at two exact
    boundaries: suppress ambiguous.jsonl, and return the existing decision-rule
    rows where --rows would write them, before legacy result printing/rating.
    Fail closed if either boundary changes. Everything that constructs labels,
    comparisons, weights and deduplication executes verbatim from the old file.
    """
    tree = ast.parse(inspect.getsource(ro.main))
    body = tree.body[0].body
    removed = returned = 0
    for i, node in enumerate(body):
        source = ast.unparse(node)
        if isinstance(node, ast.Expr) and source.startswith("(CC / 'ambiguous.jsonl').write_text("):
            body[i] = ast.Pass()
            removed += 1
        if isinstance(node, ast.If) and ast.unparse(node.test) == 'args.rows':
            body[i] = ast.parse('return sets[RULE], seap, years, dict(report)').body[0]
            returned += 1
    if (removed, returned) != (1, 1):
        raise RuntimeError('Legacy universe boundaries changed; review adapter before running.')
    tree = ast.fix_missing_locations(tree)
    namespace = dict(vars(ro), RULE=RULE)
    if sample:
        original_stream = ro.stream_seap
        procedures = [json.loads(line) for line in (ro.CC / 'procedures-ocr.jsonl').read_text().splitlines() if line.strip()]
        procedures = [p for p in procedures if p.get('type') != 'decision' and p.get('role') == 'rigged']
        notices = {n for p in procedures for n in ro.notice_numbers(p)}
        buyers = {ro.cui(p.get('buyer_cui')) for p in procedures} - {''}
        winners = set()
        for p in procedures:
            ws = p.get('winner_cui')
            winners.update(ro.cui(w) for w in (ws if isinstance(ws, list) else [ws]) if w)
        cached = {}

        def stream(years):
            for year in years:
                if year not in cached:
                    # Candidate-guided sampling is not labelling: the unchanged
                    # legacy matcher below still decides every label and weight.
                    candidates = (r for r in original_stream([year])
                                  if ro.cui(r.get('buyer_cui')) in buyers or ro.cui(r.get('winner_cui')) in winners
                                  or ro.digits(r.get('notice_init')) in notices or ro.digits(r.get('notice_award')) in notices)
                    cached[year] = list(itertools.islice(candidates, sample))
                yield from cached[year]

        namespace['stream_seap'] = stream
        # candidate_rows and buyer_rows resolve globals in their original module.
        ro.stream_seap = stream
    argv = sys.argv
    try:
        sys.argv = [str(ROOT / 'tools/romania-bid-rigging-checks.py')]
        exec(compile(tree, '<legacy Romania universe adapter>', 'exec'), namespace)
        with contextlib.redirect_stdout(Quiet()):
            return namespace['main']()
    finally:
        sys.argv = argv
        if sample:
            ro.stream_seap = original_stream


def raw_reader(norm, path):
    """Stream text exports; reuse the normalizer for binary spreadsheets/repairs."""
    with path.open('rb') as fh:
        head = fh.read(65536)
    if head.startswith(b'\xd0\xcf'):
        # xlrd's pathname mode can mmap the network file. Read it sequentially
        # once, then let the existing parser seek only in local memory.
        with contextlib.redirect_stdout(Quiet()):
            book = norm.xlrd.open_workbook(file_contents=path.read_bytes(), on_demand=True)
        header = None
        try:
            for k in range(book.nsheets):
                sheet = book.sheet_by_index(k)
                for i in range(sheet.nrows):
                    row = sheet.row_values(i)
                    if header is None:
                        header = row
                        yield row
                    elif i != 0 or [str(x).strip() for x in row] != [str(x).strip() for x in header]:
                        yield row
        finally:
            book.release_resources()
        return
    if head.startswith(b'PK'):
        # ZIP central-directory seeks must also stay off the network mount.
        book = norm.openpyxl.load_workbook(io.BytesIO(path.read_bytes()), read_only=True)
        header = None
        try:
            for sheet in book.worksheets:
                for i, row in enumerate(sheet.iter_rows(values_only=True)):
                    if header is None:
                        header = row
                        yield row
                    elif i != 0 or [str(x).strip() for x in row] != [str(x).strip() for x in header]:
                        yield row
        finally:
            book.close()
        return
    try:
        head.decode('utf-8-sig')
        encoding = 'utf-8-sig'
    except UnicodeDecodeError:
        encoding = 'cp1250'
    first = head.decode(encoding, errors='replace').splitlines()[0]
    quote = '|' if first.startswith('|') else '"'
    delimiter = max('^,;\t' if quote == '|' else '^,;\t|', key=first.count)
    with path.open(encoding=encoding, errors='replace', newline='') as fh:
        if delimiter == '^':
            header = next(fh).rstrip('\r\n').split('^')
            yield header
            buf = ''
            for line in fh:
                buf += line
                if buf.count('^') >= len(header) - 1:
                    yield buf.rstrip('\r\n').split('^')
                    buf = ''
        else:
            rows = csv.reader(fh, delimiter=delimiter, quotechar=quote)
            header = next(rows)
            yield header
            for row in rows:
                if len(row) != len(header) and delimiter == ',' and quote == '"':
                    row = norm.repair(row, header)
                if row:
                    yield row


def date(value):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, (float, int)):
        try:
            return (dt.datetime(1899, 12, 30) + dt.timedelta(days=value)).date()
        except (ValueError, OverflowError):
            return None
    value = str(value or '').strip()
    for pattern in ('%Y-%m-%d', '%d.%m.%Y', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S'):
        try:
            return dt.datetime.strptime(value[:19] if ' ' in pattern else value[:10], pattern).date()
        except ValueError:
            pass
    return None


def enrich(ro, seap, sample, progress):
    # These are the existing normalization pipeline's dependencies, not new ones.
    # The repo's xlrd is in .venv-spec; openpyxl is in the base interpreter.
    sys.path.extend(str(p) for p in (ROOT / '.venv-spec/lib').glob('*/site-packages'))
    norm = load('ro_pattern_normalizer', ROOT / 'tools/normalize-romania-seap.py')
    wanted = defaultdict(dict)

    def key(r):
        return (ro.cui(r.get('buyer_cui')), str(r.get('contract_no') or '').strip(),
                ro.digits(r.get('notice_award')), ro.cui(r.get('winner_cui')))

    for i, r in enumerate(seap):
        wanted[r['source']].setdefault(key(r), []).append(i)
    extras, headers, counts = {}, {}, Counter()
    conflicts = set()
    fields = {
        'estimate': ('valoareestimataparticipare', 'valoareestimataron', 'valoareestimata'),
        'estimate_currency': ('monedavaloareestimataparticipare', 'monedavalestimatapartic', 'monedavaloareestimata', 'moneda'),
        'notice_date': ('dataanuntparticipare', 'dataanuntinitiere', 'dataanuntai', 'datapublicareai', 'datapublicareanuntinitiere'),
        'award_date': ('dataanuntatribuire', 'datapublicareanuntatribuire'),
    }
    for j, (source, lookup) in enumerate(sorted(wanted.items())):
        progress(f'Raw sources {j}/{len(wanted)}')
        it = raw_reader(norm, ro.SEAP.parent / source)
        try:
            for header in it:
                mapping = norm.mapping(header)
                if {'buyer_cui', 'winner_cui', 'contract_no', 'notice_award'} <= mapping.keys():
                    break
            else:
                continue
            # Headers only: never put raw row values or source filenames in output.
            keys = [norm.key(h) for h in header]
            headers[str(source.split('/')[0])] = sorted(set(headers.get(str(source.split('/')[0]), [])) | set(keys))
            extra_map = {f: next((keys.index(k) for k in names if k in keys), None) for f, names in fields.items()}
            # New exports repeat the same publication-date header twice. Use
            # its position after each notice ID, never the first-name match.
            for target, id_field in (('notice_date', 'notice_init'), ('award_date', 'notice_award')):
                pos = mapping.get(id_field)
                if extra_map[target] is None and pos is not None and pos + 1 < len(keys) and keys[pos+1] == 'datapublicare':
                    extra_map[target] = pos + 1
            # Scan sequentially until the selected contracts have been reached;
            # a prefix cap here would miss candidate-guided normalized samples.
            for cells in it:
                counts['raw_records_examined'] += 1
                record = {f: str(cells[k]).strip() if k < len(cells) and cells[k] is not None else None
                          for f, k in mapping.items()}
                indices = lookup.get(key(record))
                if not indices:
                    continue
                extra = {f: cells[k] if k is not None and k < len(cells) else None for f, k in extra_map.items()}
                extra['estimate'] = norm.number(extra['estimate'])
                extra['estimate_currency'] = str(extra['estimate_currency'] or '').strip().upper()
                if 'valoareestimataron' in keys:
                    extra['estimate_currency'] = 'RON'
                extra['notice_date'] = date(extra['notice_date'])
                extra['award_date'] = date(extra['award_date'])
                extra['lot'] = record.get('lot')
                for i in indices:
                    if i in conflicts:
                        continue
                    if i in extras and extras[i] != extra:
                        conflicts.add(i)
                        extras[i] = {}  # contradictory joins remain unknown
                        counts['conflicting_raw_joins'] += 1
                    else:
                        extras[i] = extra
                if sample and all(i in extras for indices in lookup.values() for i in indices):
                    break
        finally:
            it.close()
    counts['raw_matched_contracts'] = sum(bool(e) for e in extras.values())
    return extras, headers, dict(counts)


def evaluate(ro, seap, extras, years):
    """Raw measures only. History is the observed cohort, never a fixed lookback."""
    missing = lambda x: x is None or str(x).strip().lower() in ('', 'null', 'none', 'nan')
    text = lambda x: re.sub(r'\s+', ' ', str(x or '').lower().translate(str.maketrans('ăâîșşțţ', 'aaisstt'))).strip()
    generic = set('servicii serviciilor lucrari lucrarilor executie executia proiectare proiectarea '
                  'contract contractului achizitie achizitia furnizare furnizarea proiect proiectul '
                  'tehnic tehnica asistenta consultanta documentatie software sistem informatic'.split())
    # No minimum token length or minimum overlap to make a design link.
    words = lambda title: set(re.findall(r'[a-z]+', text(title))) - generic - ro.NAME_STOP

    def kind(r):
        p = text(r.get('procedure'))
        if missing(p):
            return None
        return 'direct' if any(v in p for v in ('fara publicare', 'negociere fara', 'directa', 'cumparare')) else 'competitive'

    by_buyer, services, pair_years, designs, notices = (defaultdict(list) for _ in range(5))
    unique = set()
    for i, r in enumerate(seap):
        b, w, y = ro.cui(r.get('buyer_cui')), ro.cui(r.get('winner_cui')), ro.year_of(r)
        if not b or y is None:
            continue
        vk = (y,) + ro.value_key(dict(r, lot=extras.get(i, {}).get('lot')))
        if vk in unique:
            continue
        unique.add(vk)
        by_buyer[b].append(i)
        if w and kind(r) == 'direct':
            pair_years[b, w].append(y)
        title, cpv, d = text(r.get('title')), str(r.get('cpv') or ''), ro.signed(r)
        if title and cpv and d:
            services[b, title, cpv].append((d, i))
        if w and title and d and cpv.startswith(('7122', '7132', '7224')):
            designs[b, w].append((d, words(title), cpv))
        n = ro.digits(r.get('notice_init'))
        if n:
            notices[b, n].append(i)

    ratios = {}
    for indices in notices.values():
        vks = {ro.value_key(dict(seap[i], lot=extras.get(i, {}).get('lot'))) for i in indices}
        if len(vks) != 1:  # structural join cardinality, not a minimum evidence gate
            continue
        for i in indices:
            r, e = seap[i], extras.get(i, {})
            amount, estimate = r.get('value_ron_num'), e.get('estimate')
            if amount is not None and estimate is not None and estimate > 0 and e.get('estimate_currency') == 'RON':
                ratios[i] = 100 * amount / estimate
    directs = defaultdict(list)  # (buyer, winner, CPV group) -> signature dates of distinct direct awards
    for buyer, indices in by_buyer.items():
        for i in indices:
            r, d = seap[i], ro.signed(seap[i])
            w, cpv = ro.cui(r.get('winner_cui')), str(r.get('cpv') or '')
            if w and d and len(cpv) >= 3 and kind(r) == 'direct':
                directs[buyer, w, cpv[:3]].append(d)

    def zeros(x):
        if x is None or not math.isfinite(x) or x < 1:
            return None
        n, z = int(round(x)), 0
        while n % 10 == 0 and z < 12:
            n //= 10
            z += 1
        return z

    capped = lambda r: next((v for v in ('procedura simplificata', 'cerere de oferta', 'cumparare directa', 'achizitie directa')
                             if v in text(r.get('procedure'))), None)
    cap_max = defaultdict(float)
    for buyer, indices in by_buyer.items():
        for i in indices:
            r, c = seap[i], capped(seap[i])
            if c and r.get('value_ron_num') and ro.year_of(r) is not None:
                cap_max[buyer, ro.year_of(r), c] = max(cap_max[buyer, ro.year_of(r), c], r['value_ron_num'])
    firsts = defaultdict(Counter)  # winner -> first-digit counts over distinct contracts (cohort = labelled buyers' rows)
    for buyer, indices in by_buyer.items():
        for i in indices:
            w, x = ro.cui(seap[i].get('winner_cui')), seap[i].get('value_ron_num')
            if w and x is not None and math.isfinite(x) and x >= 1:
                firsts[w][str(int(x))[0]] += 1
    benford = {}
    for w, c in firsts.items():
        n = sum(c.values())
        benford[w] = sum(abs(c[str(k)] / n - math.log10(1 + 1 / k)) for k in range(1, 10)) / 9

    gaps, absent = {}, {}
    for buyer, indices in by_buyer.items():
        rates = [ratios[i] for i in indices if i in ratios]
        gaps[buyer] = sum(abs(100-v) for v in rates) / len(rates) if rates else None
        absent[buyer] = 100 * sum(missing(seap[i].get('procedure')) or seap[i].get('offers_num') is None
                               or seap[i].get('value_ron_num') is None for i in indices) / len(indices)

    result = {}
    for i, r in enumerate(seap):
        b, w, y = ro.cui(r.get('buyer_cui')), ro.cui(r.get('winner_cui')), ro.year_of(r)
        title, cpv, k, d = text(r.get('title')), str(r.get('cpv') or ''), kind(r), ro.signed(r)
        streak = None
        if b and w and k is not None and y is not None:
            streak = 0
            if k == 'direct':
                py = set(pair_years[b, w])
                cursor = y
                while cursor in py:
                    streak += 1
                    cursor -= 1
        prior = [(dd, j) for dd, j in services.get((b, title, cpv), []) if d and dd < d]
        transition = drop = since = None
        if prior:
            earlier = max(dd for dd, j in prior)
            js = [j for dd, j in prior if dd == earlier]
            since = (d-earlier).days
            # Tied earlier contracts must agree; no arbitrary representative.
            methods = {kind(seap[j]) for j in js}
            offers = {seap[j].get('offers_num') for j in js}
            if k is not None and None not in methods and len(methods) == 1:
                transition = k == 'direct' and methods == {'competitive'}
            if r.get('offers_num') is not None and None not in offers and len(offers) == 1:
                drop = next(iter(offers)) - r['offers_num']
        design_days = overlap = None
        if b and w and title and cpv and d and cpv.startswith(('45', '48')):
            prior_designs = [(dd, tw) for dd, tw, dc in designs.get((b, w), []) if dd < d and
                             ((cpv.startswith('45') and dc.startswith(('7122', '7132'))) or
                              (cpv.startswith('48') and dc.startswith('7224')))]
            if prior_designs:
                earlier = max(dd for dd, tw in prior_designs)
                design_days = (d-earlier).days
                overlaps = {len(words(title) & tw) for dd, tw in prior_designs if dd == earlier}
                overlap = next(iter(overlaps)) if len(overlaps) == 1 else None
        e = extras.get(i, {})
        notice, award = e.get('notice_date'), e.get('award_date')
        comparisons = ([d < notice] if notice and d else []) + ([award < notice] if notice and award else [])
        proc = text(r.get('procedure'))
        cpv3, est = cpv[:3], e.get('estimate') if e.get('estimate_currency') == 'RON' else None
        wid = re.sub(r'\D', '', str(r.get('winner_cui') or ''))
        matrix = {
            'M-OFFERS': r.get('offers_num') if k == 'competitive' else None,
            'M-RESTRICTED': (any(v in proc for v in ('restrans', 'invitatie de participare', 'cerere de oferta'))
                             if k is not None else None),
            'M-NOTICE-DAYS': (award - notice).days if k == 'competitive' and notice and award else None,
            'M-SIGN-GAP': (award - d).days if award and d else None,
            'M-SPLIT': (sum(1 for dd in directs.get((b, w, cpv3), []) if 0 < (d - dd).days <= 365)
                        if k == 'direct' and b and w and d and len(cpv) >= 3 else None),
            'M-ROUND-AMOUNT': zeros(r.get('value_ron_num')),
            'M-ROUND-EST': zeros(est),
            'M-BENFORD': benford.get(w) if w else None,
            'M-THRESHOLD': (r['value_ron_num'] / cap_max[b, y, capped(r)]
                            if capped(r) and r.get('value_ron_num') and cap_max.get((b, y, capped(r))) else None),
            'M-INDIVIDUAL': (len(wid) == 13 and wid[0] in '12345678') if wid else None,
        }
        result[i] = {
            **matrix,
            'P03-RATIO': ratios.get(i), 'P03-BUYER-GAP': gaps.get(b),
            'P07-YEARS': streak, 'P09-TRANSITION': transition,
            'P09-OFFER-DROP': drop, 'P09-DAYS': since,
            'P17-DAYS': design_days, 'P17-WORDS': overlap,
            'P20-REVERSED': any(comparisons) if comparisons else None,
            'P22-MISSING': absent.get(b),
        }
    return result


def rate_measure(curves, rows, name):
    """Same Data/cv_range/best_range/rated and nested one-SE gate as Korea/France.

    No new minimum buyer/count gate. Two folds are mathematically required to
    estimate a standard error. Binary facts keep their original truth values.
    """
    np = curves.np
    d = curves.Data(rows, name)
    base = {'measure': name, 'row': MEASURES[name][0], 'unit': MEASURES[name][2],
            'known_labels': int(d.lab.sum()), 'known_comparisons': int((~d.lab).sum()),
            'unknown_rows': sum(r['checks'][name] is None for r in rows)}
    if MEASURES[name][2] == 'binary':
        return {**base, 'binary': True, 'accepted': None,
                'rated': curves.rated(rows, name, [('true', 1, math.inf)])[0]}
    if not d.lab.any() or not (~d.lab).any():
        return {**base, 'range': None, 'accepted': False, 'reason': 'no known labels or comparisons', 'rated': None}
    edges = d.edges(np.arange(1, 100) / 100)  # existing curve search grid, not a feature threshold
    cell, ncell = d.cells(edges), len(edges)+1
    # cv_range needs a scorable fold to divide its loss matrix.
    scorable = [k for k in range(curves.FOLDS) if (d.lab & (d.fold == k)).any() and ((~d.lab) & (d.fold == k)).any()]
    if not scorable:
        return {**base, 'range': None, 'accepted': False, 'reason': 'no scorable held-out folds', 'rated': None}
    with np.errstate(divide='ignore', invalid='ignore'):
        matrix, folds = curves.cv_range(d, cell, ncell)
    if not np.isfinite(matrix).any():
        return {**base, 'range': None, 'accepted': False, 'reason': 'no eligible enriched interval', 'rated': None}
    i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
    gains = []
    for k, fold in enumerate(folds):
        if fold is not None:
            with np.errstate(divide='ignore', invalid='ignore'):
                a, b = curves.best_range(d, cell, ncell, mask=d.fold != k)
            gains.append(float(np.log(2) - fold[a, b]))
    mean = float(np.mean(gains))
    se = float(np.std(gains, ddof=1)/np.sqrt(len(gains))) if len(gains) > 1 else None
    accepted = bool(se is not None and np.isfinite(mean) and np.isfinite(se) and mean > se)
    lo = -math.inf if i == 0 else float(edges[i-1])
    hi = math.inf if j == ncell else float(edges[j-1])
    rated = curves.rated(rows, name, [('CV range', lo, hi)])[0]
    if not accepted:
        rated['decision'] = 'no points (range not accepted)'
        rated['decision_points'] = 0.0
    return {**base, 'range': [lo, hi], 'accepted': accepted, 'gain': mean, 'gain_se': se, 'rated': rated}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='stem for .md and .json; - prints aggregate results without files')
    parser.add_argument('--sample', type=int, help='positive cap on retained candidate contracts per year; sequential scans may read more')
    parser.add_argument('--temp', type=Path, default=Path.home() / '.cache/contract-signals/spill', help='disk spill directory (never /tmp); this streaming runner creates no spills')
    args = parser.parse_args()
    if args.temp.resolve().is_relative_to(Path('/tmp')):
        parser.error('--temp must not be in /tmp')
    tempfile.tempdir = str(args.temp.expanduser())
    if args.sample is not None and args.sample < 1:
        parser.error('--sample must be positive')
    stem = args.out.with_suffix('') if args.out.suffix in ('.json', '.md') else args.out
    outputs = [] if str(args.out) == '-' else [Path(str(stem) + ext) for ext in ('.md', '.json')]
    if any(p.resolve().is_relative_to(Path('/tmp')) for p in outputs):
        parser.error('--out must not be in /tmp')
    if any(p.resolve().is_relative_to(ROOT) for p in outputs):
        parser.error('--out must be outside the repository (only the two requested source files may change)')
    if any(p.exists() for p in outputs):
        parser.error('Output already exists; choose a new --out stem')
    started = time.monotonic()

    def progress(stage):
        elapsed = time.monotonic() - started
        print(f'{stage}; elapsed {elapsed:.1f}s', file=sys.stderr, flush=True)
        match = re.search(r'Raw sources (\d+)/(\d+)', stage)
        done, total = (int(match[1]), int(match[2])) if match else (0, 1)
        rate = done / elapsed if elapsed else 0
        eta = f'{(total-done)/rate:.0f}s' if rate else 'pending'
        if outputs:
            outputs[0].write_text(f'# Romania pattern checks: running\n\n{stage}; elapsed {elapsed:.1f}s.\n'
                              f'Done/total: {done}/{total}; rate: {rate:.3f} sources/s; ETA: {eta}; last error: none.\n')

    if outputs:
        print(f'Status: {outputs[0]}', file=sys.stderr, flush=True)

    ro = load('romania_legacy', ROOT / 'tools/romania-bid-rigging-checks.py')
    progress('Loading existing labelled universe')
    rows, seap, years, linking = load_universe(ro, args.sample)
    progress(f"Loaded {len(rows)} rating rows, {sum('combined' in r['groups'] for r in rows)} labels; enriching raw fields")
    extras, headers, counts = enrich(ro, seap, args.sample, progress)
    progress(f'Raw sources {len({r["source"] for r in seap})}/{len({r["source"] for r in seap})}; rating checks')
    checks = evaluate(ro, seap, extras, years)
    curves = load('romania_shared_curves', ROOT / 'tools/korea-curves.py')
    # Reuse Romania's live rating module, not Korea's label universe.
    curves.pp = ro.pp
    for row in rows:
        row['case'] = str(row.get('decision') or '')
        row['checks'] = {**checks[int(row['id'])], '_amount': row.get('value')}
    rated = []
    lines = ['Romania investigator patterns: ' + ('SAMPLE ONLY' if args.sample else 'full run'), '',
             '| Measure (unit) | Chosen [a, b) | CV accepts | Labelled share | Comparison share | LR [95% interval] |',
             '|---|---|---|---|---|---|']
    for name, (_, description, unit) in MEASURES.items():
        progress(f'Rating {name}')
        result = rate_measure(curves, rows, name)
        rated.append(result)
        res = result.get('rated')
        bounds = result.get('range')
        interval = '[' + ', '.join(format(v, '.10g') for v in bounds) + ')' if bounds else ('true' if result.get('binary') else 'not estimable')
        shares = [f"{res[g]['rate']:.2%}" if res and res[g]['rate'] is not None else 'NA' for g in ('combined', 'comparison')]
        ci = res.get('lr_ci') if res else None
        lr = f"{res['lr_shrunk']:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]" if ci else 'NA'
        lines.append(f"| {name} ({unit}) | {interval} | {result['accepted']} | {shares[0]} | {shares[1]} | {lr} |")
    stats = {'sample_candidate_cap_per_year': args.sample, 'years': years,
             'normalized_buyer_rows': len(seap), 'rating_rows': len(rows),
             'labelled_rows': sum('combined' in r['groups'] for r in rows),
             'comparison_rows': sum('comparison' in r['groups'] for r in rows),
             'labelled_buyers': len({r['buyer'] for r in rows if 'combined' in r['groups']}),
             'linking': linking, **counts, 'elapsed_seconds': round(time.monotonic()-started, 2),
             'peak_rss_mib': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024, 1)}
    lines += ['', '```json', json.dumps(stats, indent=2), '```', '',
              'Shares are buyer weighted. Unlabelled comparisons are not proven clean.',
              'One interval per numeric measure; no second range requested without evidence of a second mode.',
              'Observed histories and buyer denominators are truncated in sample mode.',
              'Missing histories remain unknown; a measured streak is limited by observed coverage.']
    # IDs only: raw continuous values are emitted per retained contract; no source text.
    payload = {'stats': stats, 'method': RULE, 'definitions': MEASURES, 'unavailable': MISSING,
               'results': rated, 'raw_measures': [{'id': i, 'measures': v} for i, v in checks.items()]}

    def finite(value):
        if isinstance(value, dict):
            return {k: finite(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [finite(v) for v in value]
        if isinstance(value, float) and not math.isfinite(value):
            return '-inf' if value == -math.inf else 'inf' if value == math.inf else None
        return value

    markdown = '\n'.join(lines) + '\n'
    encoded = json.dumps(finite(payload), indent=2, ensure_ascii=True, allow_nan=False) + '\n'
    if outputs:
        outputs[1].write_text(encoded)
        outputs[0].write_text(markdown)
    print(markdown)



if __name__ == '__main__':
    main()
