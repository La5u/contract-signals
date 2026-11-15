#!/usr/bin/env python3
"""Offline investigator-pattern checks; --sample caps rated contracts, not history loading.

--out PREFIX writes PREFIX.md and PREFIX.json. Outputs contain aggregate statistics
only; per-contract raw output contains hashes and values only. Uses Colombia's existing loader, resolver, grouping and shared rating code.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import math
import re
import resource
import time
import os
import tempfile
from statistics import median
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('colombia_existing', ROOT / 'tools/colombia-conviction-checks.py')
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)
spec = importlib.util.spec_from_file_location('colombia_curves', ROOT / 'tools/korea-curves.py')
curves = importlib.util.module_from_spec(spec)
spec.loader.exec_module(curves)
np = curves.np
MEASURES = {
    'P03 award estimate gap': 'percentage points: 100 * (award / process budget - 1)',
    'P03 buyer mean absolute estimate gap': 'percentage points: buyer-year mean absolute award estimate gap',
    'P04 direct monthly premium': 'percent above median matched open monthly price',
    'P06 amendment size': 'percent of original amount added',
    'P07 consecutive direct years': 'consecutive observed calendar years ending in signing year',
    'P08 other open buyers': 'distinct other cached buyers for supplier/category',
    'P09 previous open award': 'days since latest earlier open award for buyer/category/object',
    'P17 previous design': 'days since latest earlier design for buyer/supplier/category',
    'P17 design word overlap': 'shared non-generic normalized object words with that design',
    'P22 missing data share': 'percent of buyer-year contracts missing procedure or usable amount',
    # Cross-country matrix cells (2026-11-15).
    'M split contracts': 'other direct awards, same buyer, supplier and class, in the 365 days before (count)',
    'M near threshold': 'amount / largest amount of the same buyer-year and minor procedure (minima cuantia, seleccion abreviada de menor cuantia)',
    'M early end': 'days between liquidation and planned end of execution (positive = liquidated before the planned end)',
    'M round-percentage increase': 'distance of the added percentage to the nearest whole percent (A1), contracts with additions',
    'M round amount': 'trailing zeros of the integer contract amount (A3/A4)',
    'M round budget': 'trailing zeros of the integer process budget (A5/A6)',
    'M Benford deviation': "supplier's first-digit mean absolute deviation from Benford over its cached contracts (A7)",
}
BINARY = ['P08 direct exclusivity claim', 'M restricted or invited procedure', 'M individual supplier']
CHECKS = list(MEASURES) + BINARY
UNAVAILABLE = {
    1: 'Missing failed-round linkage and past bidder identities/prices.',
    2: 'Missing linked failed-round estimates and scope versions.',
    5: 'Missing item-level prices/markups and all-bid price vectors.',
    10: 'Missing all-bid prices.', 11: 'Missing losing bidder identities and longitudinal bid outcomes.',
    12: 'Missing bid counts and specification/clause texts; selected proponents are not all offers.',
    13: 'Missing incorporation dates, employees, revenue and reference-job values.',
    14: 'Missing historical sanctions/exclusion intervals.',
    15: 'Missing bid prices and disqualification outcomes.',
    16: 'Missing tendered and awarded item quantities.',
    18: 'Missing subcontractor identities, addresses and subcontract shares.',
    19: 'Missing all-bidder contacts/staff; winner/representative fields cannot establish bidder overlap.',
    20: 'Missing notice publication, bid closing and award timestamps; upload time is not notice time.',
    21: 'Missing lot-linked complaint decisions and upheld status.',
}


def norm(value):
    return ' '.join(re.findall(r'[a-z0-9]+', unicodedata.normalize('NFKD', str(value or '')).encode('ascii', 'ignore').decode().lower()))


def field(x, key):
    v = x.get(key)
    return v if v is not None else x.get('raw', {}).get(key)


def number(value):
    v = co.num(value)
    return v if v is not None and math.isfinite(v) else None


def positive(value):
    v = number(value)
    return v if v is not None and v > 0 else None


def procedure(x):
    v = norm(x.get('tipo_de_proceso'))
    if not v or v in ('no definido', 'no aplica', 'sin informacion'):
        return None
    if 'directa' in v:
        return 'direct'
    if any(t in v for t in ('licitacion', 'seleccion abreviada', 'concurso de meritos', 'minima cuantia')):
        return 'open'
    return 'other'


def category(x):
    v = norm(field(x, 'id_clase') or field(x, 'codigo_de_categoria_principal'))
    return v if v and v not in ('0', 'no definido', 'no aplica') else None


def object_key(x):
    v = norm(x.get('detalle_del_objeto_a_contratar'))
    # Text is used only in memory, never in output. Exact title equality is conservative.
    return hashlib.sha256(v.encode()).hexdigest() if v else None


def state(value):
    return {'status': 'unknown' if value is None else 'signal' if value else 'clear'}


def scope_words(title):
    # No minimum title/token length or overlap count. Overlap itself is a measure.
    return set(norm(title).split()) - co.STOP - {
        'diseno', 'disenos', 'estudios', 'construccion', 'ejecucion', 'fabricacion'}


def estimate_gap(x, processes):
    amount, budget = positive(x.get('cuantia_contrato')), positive(field(x, 'cuantia_proceso'))
    process = field(x, 'numero_de_proceso')
    # A process budget cannot be assigned to one contract when that process has
    # several loaded awards. This is an identity/denominator constraint, not a cut.
    if amount is None or budget is None or not process or processes[str(process)] != 1:
        return None
    return 100 * (amount / budget - 1)


def day(value):
    import datetime
    m = re.match(r'((?:19|20)\d\d)-(\d\d)-(\d\d)', str(value or ''))
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
    except ValueError:
        return None


def zeros(x):
    if x is None or x < 1:
        return None
    n, z = int(round(x)), 0
    while n % 10 == 0 and z < 15:
        n //= 10
        z += 1
    return z


MINOR = ('minima cuantia', 'seleccion abreviada de menor cuantia')


def minor(x):
    v = norm(x.get('tipo_de_proceso'))
    return next((m for m in MINOR if m in v), None)


def context(years):
    ctx = {'pair_years': defaultdict(set), 'open_other': defaultdict(set),
           'monthly': defaultdict(list), 'open_objects': defaultdict(list),
           'design': defaultdict(list), 'buyer_gap': {}, 'processes': {}, 'missing': {},
           'buyer_years': defaultdict(set), 'directs': defaultdict(list), 'minor_max': defaultdict(float),
           'firsts': defaultdict(Counter)}
    for (buyer, year), contracts in years.items():
        ctx['buyer_years'][buyer].add(year)
        processes = Counter(str(field(x, 'numero_de_proceso')) for x in contracts if field(x, 'numero_de_proceso'))
        ctx['processes'][buyer, year] = processes
        gaps = []
        for x in contracts:
            supplier, cat, obj = x.get('contractor_hash'), category(x), object_key(x)
            proc, date = procedure(x), co.signed_date(x)
            amount = positive(x.get('cuantia_contrato'))
            if supplier and cat and date and proc == 'direct':
                ctx['directs'][buyer, supplier, cat].append(date)
            if amount and minor(x):
                ctx['minor_max'][buyer, year, minor(x)] = max(ctx['minor_max'][buyer, year, minor(x)], amount)
            if supplier and amount and amount >= 1:
                ctx['firsts'][supplier][str(int(amount))[0]] += 1
            gap = estimate_gap(x, processes)
            if gap is not None:
                gaps.append(abs(gap))
            if supplier and proc == 'direct':
                ctx['pair_years'][buyer, supplier].add(year)
            if proc == 'open':
                if supplier and cat:
                    ctx['open_other'][supplier, cat].add(buyer)
                if obj and cat and date:
                    ctx['open_objects'][buyer, cat, obj].append(date)
                duration = number(co.months(x))
                if supplier and cat and obj and amount and duration is not None and duration > 0:
                    # All cached dates: no fixed same-year reference window.
                    ctx['monthly'][supplier, cat, obj, norm(x.get('tipo_de_contrato'))].append(amount / duration)
            title = norm(x.get('detalle_del_objeto_a_contratar'))
            if supplier and cat and date and re.search(r'\b(diseno|disenos)\b', title):
                ctx['design'][buyer, supplier, cat].append((date, scope_words(title)))
        ctx['buyer_gap'][buyer, year] = sum(gaps) / len(gaps) if gaps else None
        ctx['missing'][buyer, year] = (100 * sum(procedure(x) is None or positive(x.get('cuantia_contrato')) is None
                                                for x in contracts) / len(contracts)) if contracts else None
    return ctx


def features(x, buyer, year, ctx):
    supplier, cat, obj = x.get('contractor_hash'), category(x), object_key(x)
    proc, date = procedure(x), co.signed_date(x)
    amount, added, duration = positive(x.get('cuantia_contrato')), number(x.get('valor_total_de_adiciones')), number(co.months(x))
    values = dict.fromkeys(CHECKS)
    values['P03 award estimate gap'] = estimate_gap(x, ctx['processes'][buyer, year])
    values['P03 buyer mean absolute estimate gap'] = ctx['buyer_gap'][buyer, year]
    if proc == 'direct' and supplier and cat and obj and amount and duration is not None and duration > 0:
        refs = ctx['monthly'].get((supplier, cat, obj, norm(x.get('tipo_de_contrato'))), [])
        if refs:
            values['P04 direct monthly premium'] = 100 * (amount / duration / median(refs) - 1)
    if amount is not None and added is not None and added >= 0:
        values['P06 amendment size'] = 100 * added / amount
    if supplier and proc == 'direct':
        observed = ctx['pair_years'][buyer, supplier]
        start = year
        while start - 1 in observed:
            start -= 1
        # A missing predecessor buyer-year censors the run; do not invent a
        # terminating non-direct year at the cache boundary.
        if start - 1 in ctx['buyer_years'][buyer]:
            values['P07 consecutive direct years'] = year - start + 1
    reason = norm(field(x, 'causal_de_otras_formas_de') or field(x, 'justificacion_modalidad_de'))
    if proc is not None and reason and reason not in ('no definido', 'no aplica', 'sin informacion'):
        claim = proc == 'direct' and bool(re.search(r'no exist.*pluralidad|proveedor exclusivo|unico proveedor|exclusividad', reason))
        values[BINARY[0]] = claim
        if claim and supplier and cat:
            # Cache-only count, not a claim that national history is complete.
            values['P08 other open buyers'] = len(ctx['open_other'].get((supplier, cat), set()) - {buyer})
    if proc == 'direct' and cat and obj and date:
        earlier = [d for d in ctx['open_objects'].get((buyer, cat, obj), []) if d < date]
        if earlier:
            values['P09 previous open award'] = (date - max(earlier)).days
    if supplier and cat and obj and date:
        title = norm(x.get('detalle_del_objeto_a_contratar'))
        production = bool(re.search(r'\b(construccion|fabricacion|produccion|ejecucion de obra)\b', title)) and not re.search(r'\b(diseno|disenos)\b', title)
        earlier = [(d, words) for d, words in ctx['design'].get((buyer, supplier, cat), []) if d < date]
        if production and earlier:
            latest = max(d for d, _ in earlier)
            values['P17 previous design'] = (date - latest).days
            # Tied latest dates: largest overlap, no title-similarity threshold.
            values['P17 design word overlap'] = max(len(scope_words(title) & words) for d, words in earlier if d == latest)
    values['P22 missing data share'] = ctx['missing'][buyer, year]
    if proc == 'direct' and supplier and cat and date:
        values['M split contracts'] = sum(1 for d in ctx['directs'].get((buyer, supplier, cat), []) if 0 < (date - d).days <= 365)
    m = minor(x)
    if m and amount and ctx['minor_max'][buyer, year, m] > 0:
        values['M near threshold'] = amount / ctx['minor_max'][buyer, year, m]
    end, liquidated = day(x.get('fecha_fin_ejec_contrato')), day(x.get('fecha_liquidacion'))
    if end and liquidated:
        values['M early end'] = (end - liquidated).days
    if amount and added is not None and added > 0:
        pct = 100 * added / amount
        values['M round-percentage increase'] = abs(pct - round(pct))
    values['M round amount'] = zeros(amount)
    values['M round budget'] = zeros(positive(field(x, 'cuantia_proceso')))
    if supplier and ctx['firsts'].get(supplier):
        c = ctx['firsts'][supplier]
        n = sum(c.values())
        values['M Benford deviation'] = sum(abs(c[str(k)] / n - math.log10(1 + 1 / k)) for k in range(1, 10)) / 9
    v = norm(x.get('tipo_de_proceso'))
    if proc is not None and proc != 'direct':
        values['M restricted or invited procedure'] = 'seleccion abreviada de menor cuantia' in v or 'regimen especial' in v
    kind = norm(field(x, 'tipo_identifi_del_contratista'))
    if kind:
        values['M individual supplier'] = 'cedula' in kind or 'persona natural' in kind or kind == 'nuip'
    values['_amount'] = amount
    return values


def rate_measure(rows, name):
    """Delegate all selection, nested CV, bootstrap and rating to Korea curves."""
    d = curves.Data(rows, name)
    info = {'labelled': int(d.lab.sum()), 'comparisons': int((~d.lab).sum()),
            'cases': d.nc, 'buyers': d.nb}
    reason = None
    if not d.lab.any() or not len(d.comp_x):
        reason = 'no known labelled values or no known comparisons'
    else:
        edges = d.edges(np.arange(1, 100) / 100)
        cell, ncell = d.cells(edges), len(edges) + 1
        # The shared code requires two scorable folds to estimate an SE; no
        # country-specific buyer/count minimum is added.
        folds = [curves.heldout_loss(d, cell, ncell, k) for k in range(curves.FOLDS)]
        if sum(v is not None for v in folds) < 2:
            reason = 'fewer than two scorable case/buyer folds (SE undefined)'
        else:
            matrix, _ = curves.cv_range(d, cell, ncell)
            if not np.isfinite(matrix).any():
                reason = 'no eligible enriched interval across held-out folds'
    if reason:
        print(f'{name}: not estimable: {reason}')
        return {**info, 'range': {'cv_best': None, 'accepted': False, 'reason': reason, 'rated': []}}
    result = curves.curve(rows, name)
    # Keep descriptive LR/proposed points, but never expose positive adopted
    # points for an interval that failed the shared nested-CV gate.
    if not result.get('range', {}).get('accepted', False):
        for rated in result.get('range', {}).get('rated', []):
            rated['decision_points'] = 0.0
    return result


def json_safe(value):
    # Keep strict JSON; open interval endpoints remain explicit, unknowns null.
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_safe(v) for v in value]
    if isinstance(value, (float, np.floating)) and not math.isfinite(value):
        return '-inf' if value == -math.inf else 'inf' if value == math.inf else None
    if isinstance(value, np.generic):
        return value.item()
    return value


def sample_rows(rows, n):
    # Labels first, then round-robin comparisons by buyer. This is a smoke test, not an estimate.
    labelled = [r for r in rows if 'combined' in r['groups']]
    if len(labelled) >= n:
        return labelled[:n]
    by_buyer = defaultdict(list)
    for r in rows:
        if 'comparison' in r['groups']:
            by_buyer[r['buyer']].append(r)
    for contracts in by_buyer.values():
        contracts.sort(key=lambda r: hashlib.sha256(str(r['id']).encode()).hexdigest())
    out = labelled[:]
    index = 0
    while len(out) < n:
        batch = [v[index] for _, v in sorted(by_buyer.items()) if index < len(v)]
        if not batch:
            break
        out.extend(batch[:n - len(out)])
        index += 1
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', required=True, help='Report prefix (raw values: PREFIX-measures.jsonl), or - for JSON stdout only')
    p.add_argument('--sample', type=int, metavar='N')
    p.add_argument('--temp', type=Path, default=Path.home() / '.cache/contract-signals/spill')
    args = p.parse_args()
    if args.sample is not None and args.sample < 1:
        p.error('--sample must be positive')
    spill = args.temp.expanduser().resolve()
    if spill == Path('/tmp') or Path('/tmp') in spill.parents:
        p.error('--temp must be disk-backed, outside /tmp')
    spill.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = str(spill)
    os.environ['TMPDIR'] = str(spill)
    started = time.monotonic()
    records = [json.loads(line) for line in co.LEADS.read_text().splitlines() if line.strip().startswith('{"lead')]
    records = [r for r in records if r.get('outcome') in ('conviction', 'plea') and r.get('label') in ('final', 'first-instance')]
    years = co.load_years()  # Existing sequential file loader and UID deduplication.
    labelled, resolution = co.resolve(records, years)
    all_rows = co.analysis_rows(years, labelled, False)
    robust_ids = {r['id'] for r in co.analysis_rows(years, labelled, True)}
    selected = sample_rows(all_rows, args.sample) if args.sample else all_rows
    del all_rows
    ctx = context(years)
    # analysis_rows uses the last label for each UID. Restore exactly that label's
    # original case, rather than treating contracts as independent cases.
    by_uid = {l['uid']: l for l in labelled}
    lookup = {x['uid']: (x, buyer, year) for (buyer, year), contracts in years.items() for x in contracts}
    for row in selected:
        x, buyer, year = lookup[row['id']]
        row['case'] = f"case:{by_uid[row['id']]['case']}" if row['id'] in by_uid else None
        row['checks'] = features(x, buyer, year, ctx)
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        results = {name: rate_measure(selected, name) for name in MEASURES}
        binaries = [dict(r, checks={name: state(r['checks'][name]) for name in BINARY}) for r in selected]
        co.CHECKS = BINARY
        binary_results = co.report_rows(binaries, 'Binary facts')
        # Rate the chosen intervals on the existing one-per-case subset; do not
        # select a different range on that subset.
        robust = [r for r in selected if r['id'] in robust_ids]
        robustness = {}
        for name, result in results.items():
            bounds = result.get('range', {}).get('cv_best')
            if bounds is not None:
                robustness[name] = curves.rated(robust, name, [('chosen interval, one per case', *bounds)])
                for rated in robustness[name]:
                    rated['range_accepted'] = result['range']['accepted']
                    if not rated['range_accepted']:
                        rated['decision_points'] = 0.0
                        rated['decision'] = 'no points (range not accepted)'
        robustness['binary'] = co.report_rows([r for r in binaries if r['id'] in robust_ids], 'Binary facts, one per case')
    meta = {'sample_cap': args.sample, 'rated_contracts': len(selected), 'loaded_contracts': len(lookup),
            'entity_years': len(years), 'resolution': dict(resolution),
            'label_counts_loaded': dict(Counter(l['label'] for l in labelled)),
            'elapsed_seconds': round(time.monotonic() - started, 3),
            'peak_rss_mib': round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            'temp': str(spill), 'rating_min_buyers': curves.pp.MIN_BUYERS, 'bootstrap_draws': curves.pp.BOOT,
            'range_bootstrap_draws': curves.BOOT_CUT,
            'evaluable': {c: sum(r['checks'][c] is not None for r in selected) for c in CHECKS},
            'measure_units': MEASURES}
    heading = '# Colombia investigator pattern checks\n\n' + ('SAMPLE ONLY; biased smoke test, not calibration evidence.\n\n' if args.sample else '')
    markdown = heading + '```json\n' + json.dumps(meta, indent=2) + '\n```\n' + buffer.getvalue()
    output = {'metadata': meta, 'unavailable': UNAVAILABLE, 'measures': results,
              'binary': binary_results, 'one_per_case': robustness}
    digest = lambda v: hashlib.sha256(str(v).encode()).hexdigest()
    def raw_rows():
        for r in selected:
            yield {'id_hash': digest(r['id']), 'buyer_hash': digest(r['buyer']),
                   'case_hash': digest(r['case']) if r['case'] else None,
                   'measures': {n: r['checks'][n] for n in CHECKS}}
    if args.out == '-':
        output['raw_measures'] = list(raw_rows())
        print(json.dumps(json_safe(output), allow_nan=False))
        return
    dest = Path(args.out).expanduser()
    if dest.suffix in ('.json', '.md'):
        dest = dest.with_suffix('')
    if dest.resolve() == Path('/tmp') or Path('/tmp') in dest.resolve().parents:
        p.error('--out must be outside /tmp')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.with_suffix('.md').write_text(markdown)
    dest.with_suffix('.json').write_text(json.dumps(json_safe(output), indent=2, allow_nan=False) + '\n')
    with dest.with_name(dest.name + '-measures.jsonl').open('w') as f:
        for raw in raw_rows():
            f.write(json.dumps(raw, allow_nan=False) + '\n')
    print(markdown)


if __name__ == '__main__':
    main()
