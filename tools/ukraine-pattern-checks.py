#!/usr/bin/env python3
"""Offline investigator-pattern raw measures and shared case/buyer-held-out calibration.

--out is a prefix for aggregate .md and .json reports. No entity text is emitted.
--sample N limits feature work/history to N rows and direct discovery to N candidate tenders.
--memory --sample N runs entirely in memory when the spill directory is unwritable.
Run with PYTHONDONTWRITEBYTECODE=1 to avoid import bytecode writes.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
import gzip
import hashlib
import math
import os
from fractions import Fraction
import numpy as np
import json
from pathlib import Path
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load

base = load('pattern_base', 'tools/ukraine-round-amend-checks.py')
pp, cand, vc = base.pp, base.cand, base.vc
related = load('pattern_related', 'tools/ukraine-related-parties.py')
ROOT = base.ROOT
curves = load('ukraine_pattern_curves', 'tools/korea-curves.py')
PLAN = 'research/calibration/ukraine-pattern-checks-plan.md'
# Keys are pattern numbers; suffixes distinguish separately calibrated measures.
CHECKS = {
    '1': 'Failed rounds before direct (count)', '2': 'Failed-round estimate increase (%)',
    '3': 'Buyer exact-ceiling share (%)',
    '3-ratio': 'Award / estimate (ratio)', '4': 'Direct unit-price premium (%)',
    '4-buyer': 'Direct unit-price premium over the same buyer\'s competitive price, any supplier (%)',
    '5a': 'Matched independent-supplier lines (count)',
    '5a-spread': 'Matched-line markup spread (percentage points)',
    '5a-markup': 'Minimum matched-line markup (%)',
    '5b': 'Exact bidder-price-ratio recurrence (events)',
    '6': 'Amendment distance from applicable cap (percentage points)',
    '7a': 'Consecutive direct pair-years (years)', '7b': 'Same-day direct pair (contracts)',
    '7b-limit': 'Amount / applicable direct-award limit (ratio)',
    '8': 'Sole-source winner competitive elsewhere',
    '9': 'Competition to direct', '9-offers': 'Prior minus current offers (count)',
    '10': 'Lowest-two bid gap (%)', '11': 'Prior cover losses before win (events)',
    '12': 'Lone bids with restrictive clause (count)', '13': 'Winner age (days)',
    '14': 'Signing during exclusion', '15': 'Cheaper rejected bids below highest winner (count)',
    '16': 'Extra quantity with unawarded valid lot (%)',
    '17': 'Days since nearest prior design award (days)',
    '18': 'Related reciprocal subcontractor', '19': 'Bidders share contact or address',
    '20': 'Dates in wrong order', '21': 'Upheld complaint on awarded lot',
    '22': 'Buyer missing-key-field share (%)',
    'Y3-deadline': 'Winner bid before the deadline (hours)', 'Y3-last': 'Winner submitted last, ties included',
    'N2': 'Contract signed on a weekend',
    '57': 'Rotation: co-bidders\' wins against this winner at the buyer within 365 days (count)',
    '57-past': 'Rotation, past only: co-bidders\' wins against this winner at the buyer in the 365 days before (count)',
    '57-share': 'Rotation share, past only: #57-past / earlier tenders at the buyer (365 days) where the winner and a co-bidder both bid',
}
DIRECT_CHECKS = {'4', '4-buyer', '7a', '7b', '8'}
BINARY = {'8', '9', '14', '18', '19', '20', '21', 'Y3-last', 'N2'}
UNAVAILABLE = {
    '1': 'No linked failed-round bidder/price history in contract-row cohort.',
    '2': 'No failed-round scope/version and estimate series in contract-row cohort.',
    '7b-limit': 'No validated dated applicable direct-award limit; historical bands removed.',
    '6': 'No signed-to-final unit-price versions or applicable dated cap/review rule.',
    '12': 'Document metadata is not restrictive-clause text matched to each lot.',
    '14': 'No dated supplier exclusion intervals linked to these rows.',
    '18': 'subcontractingDetails is text; no structured subcontractor identifiers/address pairs.',
}


def digest(value):
    return hashlib.sha256(str(value).encode()).hexdigest()


def day(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) else None


def money(value):
    value = value or {}
    n = number(value.get('amount'))
    if n is None or n <= 0 or not value.get('currency') or not isinstance(value.get('valueAddedTaxIncluded'), bool):
        return None
    return n, value['currency'], value['valueAddedTaxIncluded']


def item_key(item):
    cpv = (item.get('classification') or {}).get('id')
    unit = (item.get('unit') or {}).get('code')
    description = ' '.join(str(item.get('description') or '').casefold().split())
    return (cpv, unit, digest(description)) if cpv and unit and description else None


def line_prices(contract, items):
    """{item key: [price]} for #4-buyer: the item's unit value, or for a single-item contract its value / quantity
    (unit prices are given on ~9 % of contracts; 2026-11-15 sample)."""
    out = {}
    for item in items:
        key = item_key(item)
        price = money((item.get('unit') or {}).get('value'))
        if not price and len(items) == 1:
            value, qty = money(contract.get('value')), number(item.get('quantity'))
            if value and qty and qty > 0:
                price = (value[0] / qty,) + value[1:]
        if key and price:
            out.setdefault(key, []).append(price)
    return out


# #4-buyer reference lines from the labelled buyers' competitive tenders outside the cohort (feed index mode only):
# {digest(buyer EDRPOU): [{'date': date, 'prices': {key: [price]}}]}. Used by #4-buyer only, never rated.
REFERENCES = {}


def scoped_items(items, lot, lots):
    return [i for i in items or [] if not lots or i.get('relatedLot') == lot]


def slim(row, tender, register):
    """Raw text stays in memory for one tender; retain hashes/numbers/booleans only."""
    out = {'id': row['id'], 'buyer': digest(row.get('buyerId') or row['id']),
           'buyer_known': bool(row.get('buyerId')),
           'date': day(row.get('date')), 'direct': row.get('procedure') in pp.NON_COMPETITIVE,
           'procedure': row.get('procedure'), 'offers': number(row.get('offers')),
           'amount': number(row.get('amount')), 'cpv': row.get('cpv') or '',
           'winners': {digest(s.get('id')) for s in row.get('supplierIds') or [] if s.get('id')},
           'checks': dict.fromkeys(CHECKS), 'prices': {}, 'bids': {}, 'currency': row.get('currency')}
    if tender is None:
        return out
    award = next((a for a in tender.get('awards') or [] if a.get('id') == row.get('awardId')), {})
    contract = next((c for c in tender.get('contracts') or [] if c.get('contractID') == row.get('contractId')), {})
    lot = award.get('lotID') or row.get('lotId')
    lots = tender.get('lots') or []
    scope_known = not lots or bool(lot)
    out['scope'] = digest(' '.join(str(tender.get('title') or '').casefold().split()))
    out['created'] = day(tender.get('dateCreated'))
    out['reason'] = ' '.join(str(tender.get(k) or '') for k in ('cause', 'procurementMethodRationale')).casefold()
    out['kind'] = (tender.get('procuringEntity') or {}).get('kind')
    lot_obj = next((v for v in lots if v.get('id') == lot), {})
    expected = money(lot_obj.get('value') if lots else tender.get('value'))
    awarded = money(award.get('value'))
    out['ceiling'] = (awarded[0] / expected[0]
                      if expected and awarded and expected[1:] == awarded[1:] and scope_known else None)
    selected = cand.awarded_lot_bids(row, tender)
    if selected is not None and scope_known:
        _, bidders, unidentified = selected
        for bidder, (bid, lv, _) in bidders.items():
            price = money((lv or bid).get('value'))
            if price:
                out['bids'][digest(bidder)] = (price, cand.rejected(tender, bid, lot))
        values = sorted(v[0][0] for v in out['bids'].values())
        comparable = len({v[0][1:] for v in out['bids'].values()}) <= 1
        complete = not unidentified and len(out['bids']) == len(bidders)
        if complete and comparable and len(values) >= 2:
            out['checks']['10'] = 100 * (values[1] - values[0]) / values[0]
        if complete and comparable and awarded and values and awarded[1:] == next(iter(out['bids'].values()))[0][1:]:
            cheaper = [(p, rejected) for p, rejected in out['bids'].values() if p[0] < awarded[0]]
            # Exact highest-price fact; no currency-unit tolerance or minimum rejected count.
            # Known whenever >= 2 comparable bids (the pattern is impossible with one); 0 when the winner is not the
            # highest or a cheaper bid was not rejected (fixed 2026-11-14: those were unknown, so only tenders showing
            # the pattern, plus one-bid zeros, were rated and the LR was inflated by construction).
            if len(values) >= 2:
                out['checks']['15'] = (len(cheaper) if awarded[0] == values[-1]
                                       and all(rejected for _, rejected in cheaper) else 0)
        # Bid timing (matrix rows 'winner submits close to deadline' / 'last', Korea Y3): the bid's own date, or its
        # lot value's; known only when every selected bid has one and the tender period end is published.
        end_at = cand.instant((tender.get('tenderPeriod') or {}).get('endDate'))
        winner_ids = {s.get('id') for s in row.get('supplierIds') or [] if s.get('id')}
        times = {b: cand.instant(bid.get('date') or (lv or {}).get('date')) for b, (bid, lv, _) in bidders.items()}
        win_times = [t for b, t in times.items() if b in winner_ids and t]
        if end_at and len(win_times) == 1 and win_times[0] <= end_at:
            out['checks']['Y3-deadline'] = (end_at - win_times[0]).total_seconds() / 3600
        if not unidentified and len(times) >= 2 and all(times.values()) and len(win_times) == 1:
            out['checks']['Y3-last'] = win_times[0] >= max(times.values())
        feats = cand.bid_features(row, tender)
        contacts = [feats.get('K1 shared-contact'), feats.get('K2 shared-address')]
        out['checks']['19'] = True if True in contacts else False if all(v is False for v in contacts) else None
    if scope_known:
        for item in scoped_items(contract.get('items'), lot, lots):
            key = item_key(item)
            price = money((item.get('unit') or {}).get('value'))
            if key and price:
                out['prices'].setdefault(key, []).append(price)
        out['line_prices'] = line_prices(contract, scoped_items(contract.get('items'), lot, lots))
        # Quantity change is measured only with a valid unawarded lot as context.
        requested = {i.get('id'): i for i in scoped_items(tender.get('items'), lot, lots)}
        pairs = [(requested.get(i.get('id')), i) for i in scoped_items(contract.get('items'), lot, lots)]
        pairs = [(a, b) for a, b in pairs if a and item_key(a) and item_key(a) == item_key(b)
                 and number(a.get('quantity')) is not None and number(b.get('quantity')) is not None]
        if pairs:
            valid_void = False
            for other in lots:
                lid = other.get('id')
                if lid == lot or any(a.get('lotID') == lid and a.get('status') == 'active' for a in tender.get('awards') or []):
                    continue
                # Only an explicitly active, non-rejected bid establishes validity.
                valid_void |= any(b.get('status') == 'active' and not cand.rejected(tender, b, lid)
                                  and any(v.get('relatedLot') == lid and v.get('status', 'active') == 'active'
                                          for v in b.get('lotValues') or []) for b in tender.get('bids') or [])
            complete_quantities = len(pairs) == len(scoped_items(contract.get('items'), lot, lots))
            if valid_void and complete_quantities and all(a['quantity'] > 0 for a, _ in pairs):
                out['checks']['16'] = max(100 * (b['quantity'] / a['quantity'] - 1) for a, b in pairs)
        complaints = []
        for obj in [tender] + (tender.get('awards') or []) + (tender.get('qualifications') or []):
            for c in obj.get('complaints') or []:
                cl = c.get('relatedLot') or obj.get('lotID')
                if not lots or cl == lot:
                    complaints.append(c)
        # Claims are not official upheld complaints. Legacy 'resolved' alone is ambiguous.
        official = [c for c in complaints if c.get('type') == 'complaint']
        upheld = any(c.get('status') == 'satisfied' or c.get('resolutionType') == 'satisfied' for c in official)
        ambiguous = any(c.get('status') in ('resolved', 'answered', 'pending', 'accepted') and
                        c.get('resolutionType') != 'satisfied' for c in official)
        out['checks']['21'] = True if upheld else None if ambiguous else False
    winners = row.get('supplierIds') or []
    created = day(row.get('tenderCreated'))
    # A single identified legal-entity winner and one unambiguous registration date.
    if len(winners) == 1 and related.edrpou(winners[0].get('id')) and created:
        entry = register.get(winners[0]['id'])
        dates = {day(v) for v in entry.get('registered', []) if day(v)} if entry else set()
        if len(dates) == 1:
            age = (created - dates.pop()).days
            out['checks']['13'] = age if age >= 0 else None
    signed = cand.instant(contract.get('dateSigned'))
    # Weekend signature (Korea N2): the local calendar date as published (Kyiv offset in the timestamp).
    signed_text = str(contract.get('dateSigned') or '')
    if len(signed_text) >= 10 and signed_text[:4].isdigit():
        try:
            out['checks']['N2'] = date.fromisoformat(signed_text[:10]).weekday() >= 5
        except ValueError:
            pass
    end = cand.instant((tender.get('tenderPeriod') or {}).get('endDate'))
    award_date = cand.instant(award.get('date'))
    notice = cand.instant(tender.get('noticePublicationDate') or tender.get('dateCreated'))
    tests = [a < b for a, b in ((signed, end), (award_date, notice)) if a and b]
    out['checks']['20'] = True if any(tests) else False if len(tests) == 2 else None
    # Do not retain rationale text (it can contain entity names).
    reason = out.pop('reason')
    out['sole'] = 'noCompetition' in str(tender.get('cause') or '') or any(
        token in reason for token in ('відсутність конкуренції', 'no competition'))
    return out


def add_history(rows):
    """Observed-cohort descriptors; missing context is unknown, never a fabricated zero."""
    by_scope, by_pair = defaultdict(list), defaultdict(list)
    unique = {}
    for r in rows:
        unique.setdefault(r['event'], r)
    ceiling, missing, competitive = defaultdict(list), defaultdict(list), defaultdict(list)
    buyer_competitive = defaultdict(list)   # #4-buyer: same buyer's competitive lines, any supplier
    for r in unique.values():
        if r.get('scope'):
            by_scope[r['buyer'], r['scope']].append(r)
        if r.get('ceiling') is not None and not r['direct']:
            ceiling[r['buyer']].append(r['ceiling'])
        missing[r['buyer']].append(any((r['offers'] is None or r['offers'] < 1, not r['procedure'],
                                       r['amount'] is None or r['amount'] <= 0)))
        # Two participants are structurally necessary for observed competition, not a risk cut.
        if not r['direct'] and r['offers'] is not None and r['offers'] > 1:
            for w in r['winners']:
                competitive[w].append(r)
            if r['buyer_known'] and r.get('line_prices'):
                buyer_competitive[r['buyer']].append({'date': r['date'], 'prices': r['line_prices']})
    # Contract-level history is needed for same-day counts; repeated bid events use unique above.
    for r in {r['id']: r for r in rows}.values():
        for w in r['winners']:
            by_pair[r['buyer'], w].append(r)
    ratios, losses = defaultdict(list), defaultdict(list)
    for r in unique.values():
        if not r['date']:
            continue
        for winner in r['winners'] & r['bids'].keys():
            wp = r['bids'][winner][0]
            for loser, (p, _) in r['bids'].items():
                if loser == winner or wp[1:] != p[1:]:
                    continue
                ratio = Fraction(str(p[0])) / Fraction(str(wp[0]))
                ratios[winner, loser, ratio].append(r)
                losses[r['buyer'], winner, loser].append((r['date'], p[0] >= wp[0]))
    # #57 rotation (Korea B10/G2 as a count, no fixed cut-off): the buyer's bid events with identified bidders.
    buyer_events = defaultdict(list)
    for r in unique.values():
        if r['date'] and r['buyer_known'] and len(r['bids']) >= 2:
            buyer_events[r['buyer']].append(r)
    loss_index = defaultdict(list)
    for key, events in losses.items():
        loss_index[key[0], key[2]].append((key, events))
    for r in rows:
        c, d = r['checks'], r['date']
        cv, mm = ceiling[r['buyer']], missing[r['buyer']]
        # Equality to the published ceiling is an identity, with no fitted near-ceiling tolerance.
        c['3'] = 100 * sum(v == 1 for v in cv) / len(cv) if cv and r['buyer_known'] else None
        c['3-ratio'] = r.get('ceiling')
        c['22'] = 100 * sum(mm) / len(mm) if mm and r['buyer_known'] else None
        if not d or not r['buyer_known']:
            continue
        if r.get('scope'):
            prior = [p for p in by_scope[r['buyer'], r['scope']] if p['date'] and p['date'] < d]
            c['9'] = any(r['direct'] and not p['direct'] for p in prior) if prior else None
            offers = [p['offers'] - r['offers'] for p in prior
                      if p['offers'] is not None and r['offers'] is not None]
            c['9-offers'] = max(offers) if offers else None
        pairs = {p['id']: p for w in r['winners'] for p in by_pair[r['buyer'], w]}.values()
        if r['direct'] and r['winners']:
            runs, counts = [], []
            for w in r['winners']:
                years = {p['date'].year for p in by_pair[r['buyer'], w]
                         if p['direct'] and p['date'] and p['date'] <= d}
                run, year = 0, d.year
                while year in years:
                    run += 1
                    year -= 1
                runs.append(run)
                counts.append(len({p['id'] for p in by_pair[r['buyer'], w]
                                   if p['direct'] and p['date'] == d}))
            c['7a'], c['7b'] = max(runs), max(counts)
            if r.get('sole'):
                c['8'] = any(p['buyer'] != r['buyer'] and p['date'] and p['date'] <= d
                             and str(p['cpv'])[:4] == str(r['cpv'])[:4]
                             for w in r['winners'] for p in competitive[w])
            premiums = []
            for key, prices in r['prices'].items():
                if len(prices) != 1:
                    continue
                now = prices[0]
                reference = [(p['date'], old[0]) for w in r['winners'] for p in competitive[w]
                             if p['date'] and p['date'] < d for old in p['prices'].get(key, []) if old[1:] == now[1:]]
                if reference:
                    latest = max(dt for dt, _ in reference)
                    prices_at_date = {price for dt, price in reference if dt == latest}
                    if len(prices_at_date) == 1:
                        premiums.append(100 * (now[0] / prices_at_date.pop() - 1))
            c['4'] = max(premiums) if premiums else None

            def premium_over(references):
                found = []
                for key, prices in (r.get('line_prices') or {}).items():
                    if len(prices) != 1:
                        continue
                    now = prices[0]
                    ref = [(p['date'], old[0]) for p in references if p['date'] and p['date'] < d
                           for old in p['prices'].get(key, []) if old[1:] == now[1:]]
                    if ref:
                        latest = max(dt for dt, _ in ref)
                        at = {price for dt, price in ref if dt == latest}
                        if len(at) == 1:
                            found.append(100 * (now[0] / at.pop() - 1))
                return max(found) if found else None
            c['4-buyer'] = premium_over(buyer_competitive[r['buyer']] + REFERENCES.get(r['buyer'], []))
        candidates = []
        for p in by_scope.get((r['buyer'], r.get('scope')), []):
            if not p['date'] or p['date'] >= d or not r['winners'] or not p['winners'] or r['winners'] & p['winners']:
                continue
            rr = []
            for k in r['prices'].keys() & p['prices'].keys():
                a, b = r['prices'][k], p['prices'][k]
                if len(a) == len(b) == 1 and a[0][1:] == b[0][1:]:
                    rr.append(100 * (a[0][0] / b[0][0] - 1))
            if rr:
                candidates.append((p['date'], p['id'], rr))
        if candidates:
            # Nearest earlier comparator; hash breaks same-date ties without reading labels.
            rr = max(candidates, key=lambda v: (v[0], digest(v[1])))[2]
            c['5a'], c['5a-markup'] = len(rr), min(rr)
            c['5a-spread'] = max(rr) - min(rr) if len(rr) > 1 else None
        repeated = []
        for winner in r['winners'] & r['bids'].keys():
            wp = r['bids'][winner][0]
            for loser, (p, _) in r['bids'].items():
                if loser != winner and wp[1:] == p[1:]:
                    ratio = Fraction(str(p[0])) / Fraction(str(wp[0]))
                    repeated.append(sum(x['date'] <= d for x in ratios[winner, loser, ratio]))
        c['5b'] = max(repeated) if repeated else None
        bidders = r['bids'].keys()
        own = r['winners'] & bidders
        if len(bidders) >= 2 and len(own) == 1:
            w = next(iter(own))
            others = bidders - {w}
            c['57'] = sum(1 for p in buyer_events[r['buyer']] if p['event'] != r['event'] and abs((p['date'] - d).days) <= 365
                          and w in p['bids'] and p['winners'] & others)
            # Past-only variant (site-usable): earlier tenders only.
            past = [p for p in buyer_events[r['buyer']] if p['event'] != r['event'] and 0 < (d - p['date']).days <= 365]
            c['57-past'] = sum(1 for p in past if w in p['bids'] and p['winners'] & others)
            # Controls for the rotation check (underscore keys are not rated): opportunities to rotate, buyer activity.
            c['_cobid_past'] = sum(1 for p in past if w in p['bids'] and others & p['bids'].keys())
            c['_buyer_past'] = len(past)
            c['_nbids'] = len(bidders)
            c['57-share'] = c['57-past'] / c['_cobid_past'] if c['_cobid_past'] else None
        histories = [entry for w in r['winners'] for entry in loss_index[r['buyer'], w]]
        cover = [len([v for dt, v in ev if dt < d]) for (buyer, winner, loser), ev in histories
                 if any(dt < d for dt, _ in ev) and all(v for dt, v in ev if dt < d)
                 and not any(dt < d for dt, _ in losses.get((buyer, loser, winner), []))]
        # 0 when the winner has earlier losses at this buyer but no pair is a persistent cover (fixed 2026-11-14: was
        # unknown, which rated only tenders showing the pattern); unknown only without any earlier history.
        c['11'] = max(cover) if cover else 0 if any(dt < d for (_, _, _), ev in histories for dt, _ in ev) else None
        if str(r['cpv']).startswith('45'):
            days = [(d - p['date']).days for p in pairs if p['date'] and p['date'] < d
                    and str(p['cpv']).startswith(('712', '7132'))]
            c['17'] = min(days) if days else None


def case_groups(rows):
    """Reuse published case identifiers; merge overlapping case links to keep them in one fold."""
    source = json.loads((base.LABELS / 'ukraine-amcu-plus-linked.json').read_text())
    cases = {v['reyestr_id']: v.get('case_number') or v['reyestr_id'] for v in source['verdicts']}
    parent = {}
    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    linked = {}
    for row in rows:
        keys = [digest(cases.get(v, v)) for v in row.get('verdict_ids') or []]
        # Unlinked labelled rows share a buyer fallback rather than pretending independent cases.
        keys = keys or ['buyer:' + digest(row.get('buyerId') or row['id'])]
        linked[row['id']] = keys
        for key in keys:
            parent[root(key)] = root(keys[0])
    return {rid: root(keys[0]) for rid, keys in linked.items()}


def index_candidates(index_dir, pairs, excluded, competitive=False):
    """Same-buyer direct-award candidates from tools/fetch-prozorro-feed-index.py parts (site search cannot list old
    direct awards). Returns {tenderID: (buyer, internal id)}; the last feed row of a tenderID wins (latest state)."""
    years = defaultdict(set)
    for buyer, year in pairs:
        years[buyer].add(year)
    latest = {}
    for part in sorted(Path(index_dir).glob('part-*.jsonl.gz')):
        with gzip.open(part, 'rt', encoding='utf-8') as f:
            for line in f:
                r = json.loads(line)
                tid = r.get('tenderID') or ''
                if r.get('buyer') in years and tid:
                    latest[tid] = r
    return {tid: (r['buyer'], r['id']) for tid, r in latest.items()
            if tid not in excluded and r.get('status') == 'complete'
            and (r.get('method') not in pp.NON_COMPETITIVE if competitive else r.get('method') in pp.NON_COMPETITIVE)
            and ('' in years[r['buyer']] or tid[3:7] in years[r['buyer']])}


def prefetch(fetcher, urls, workers, progress):
    """Fill the URL cache with `workers` parallel requests (each worker its own Fetcher on the same cache directory: one
    file per URL, so writes never collide; the shared request counter file is not touched). Failures stay uncached."""
    from concurrent.futures import ThreadPoolExecutor
    import threading
    local = threading.local()

    def one(url):
        if not hasattr(local, 'f'):
            local.f = vc.bc.Fetcher(fetcher.dir, budget=10 ** 12, network=True, prior=0, opener=fetcher.opener,
                                    min_interval=fetcher.min_interval * workers)
            local.f._save_state = lambda: None
        try:
            local.f.fetch(url)
            return None
        except Exception as error:   # Blocked/Throttled/HTTP errors: leave uncached, report the type only
            return type(error).__name__
    errors = Counter()
    with ThreadPoolExecutor(workers) as pool:
        for n, err in enumerate(pool.map(one, urls), 1):
            if err:
                errors[err] += 1
            if n % 50 == 0 or n == len(urls):
                progress('direct comparison prefetch', n, len(urls), dict(errors) or None)
    return errors


def direct_comparisons(cohort, fetcher, sample, progress, index_dir=None, workers=1):
    """Same-buyer/year direct-award comparison tenders; verify procedure and signed contracts from tender details.

    Candidates come from the feed index when index_dir is given, else from cached site-search listings (which miss old
    direct awards). No listing is treated as a contract. Missing pages/details are coverage gaps.
    Sample mode caps candidate tender inspections (hash order, so a uniform sample); it is not a census.
    """
    labelled = [r for r in cohort if r['label'] == 'collusion'
                and r.get('finality') in pp.ELIGIBLE and r.get('procedure') in pp.NON_COMPETITIVE]
    positives = [r for r in labelled if r.get('buyerId') and r['buyerId'] != '00000000']
    buyers = {r['buyerId'] for r in positives}
    pairs = {(r['buyerId'], r['tenderID'][3:7]) for r in cohort if r.get('buyerId') in buyers}
    # Also use cached all-year listings when present; do not require new cache coverage.
    pairs |= {(buyer, '') for buyer in buyers if fetcher.cached(vc.search_url(buyer, 1))}
    excluded = {r['tenderID'] for r in cohort if r['label'] != 'comparison'}
    candidates, internal_ids, gaps = {}, {}, 0
    rated_pairs = pairs
    if index_dir:
        pairs = {(b, y) for b, y in pairs if y}
        rated_pairs = set(pairs)
        # History only: every earlier year of each labelled buyer (2015 = Prozorro start), so the consecutive-year run
        # (#7a) and same-day counts see the buyer's whole past; these rows are not rated (direct_comparison_eligible).
        last = defaultdict(int)
        for b, y in pairs:
            last[b] = max(last[b], int(y))
        history = {(b, str(y)) for b in last for y in range(2015, last[b] + 1)}
        for tid, (buyer, internal) in index_candidates(index_dir, pairs | history, excluded).items():
            candidates[tid], internal_ids[tid] = buyer, internal
    for pair_index, (buyer, year) in enumerate(sorted(pairs) if not index_dir else [], 1):
        page, count = 1, 0
        while True:
            hit = fetcher.fetch(vc.search_url(buyer, page, year or None))
            if not hit or hit['status'] != 200:
                gaps += 1
                break
            body = json.loads(hit['body'])
            items = body.get('data') or []
            for item in items:
                tid = item.get('tenderID') or ''
                if tid not in excluded and (not year or tid[3:7] == year) and item.get('status') == 'complete':
                    candidates[tid] = buyer
            count += len(items)
            if not items or count >= body.get('total', count):
                break
            page += 1
        progress('direct comparison listings', pair_index, len(pairs), 'uncached listing page' if gaps else None)
    references = {}
    if index_dir:
        # #4-buyer references: every complete competitive tender of the labelled buyers up to their last labelled year.
        refs = index_candidates(index_dir, pairs | history, excluded, competitive=True)
        urls = [vc.bc.tender_url(i) for _, i in refs.values()]
        if workers > 1 and fetcher.network:
            prefetch(fetcher, [u for u in urls if not fetcher.cached(u)], workers, progress)
        for n, (tid, (buyer, internal)) in enumerate(sorted(refs.items()), 1):
            raw = fetcher.fetch(vc.bc.tender_url(internal))
            if n % 500 == 0:
                progress('#4-buyer references', n, len(refs))
            tender = json.loads(raw['body'])['data'] if raw and raw['status'] == 200 else None
            if not tender or ((tender.get('procuringEntity') or {}).get('identifier') or {}).get('id') != buyer:
                continue
            for contract in tender.get('contracts') or []:
                if contract.get('status') != 'active':
                    continue
                when = day(contract.get('dateSigned') or contract.get('date'))
                prices = line_prices(contract, contract.get('items') or [])
                if when and prices:
                    references.setdefault(digest(buyer), []).append({'date': when, 'prices': prices})
        REFERENCES.clear()
        REFERENCES.update(references)
    out, inspected, uncached = {}, 0, 0
    ordered = sorted(candidates, key=digest)
    if workers > 1 and fetcher.network:
        chosen = ordered[:sample] if sample else ordered
        urls = [u for u in (vc.bc.tender_url(internal_ids[t]) for t in chosen if internal_ids.get(t))
                if not fetcher.cached(u)]
        prefetch(fetcher, urls, workers, progress)
    for tid in ordered[:sample] if sample else ordered:
        inspected += 1
        progress('direct comparison details', inspected, min(len(ordered), sample) if sample else len(ordered))
        # resolve() is deliberately not used: its error reporting may include source text.
        internal = internal_ids.get(tid)
        if not internal:
            hit = fetcher.fetch(vc.imp.DETAILS.format(tender_id=tid))
            internal = json.loads(hit['body']).get('id') if hit and hit['status'] == 200 else None
        raw = fetcher.fetch(vc.bc.tender_url(internal)) if internal else None
        tender = json.loads(raw['body'])['data'] if raw and raw['status'] == 200 else None
        if tender is None:
            uncached += 1
            continue
        buyer = ((tender.get('procuringEntity') or {}).get('identifier') or {}).get('id')
        if (buyer != candidates[tid] or tender.get('tenderID') != tid
                or tender.get('status') != 'complete'
                or tender.get('procurementMethodType') not in pp.NON_COMPETITIVE):
            continue
        row, _ = vc.representative_row(tender, {'label': 'comparison', 'finality': None, 'verdict_ids': []})
        if row:
            row['history_only'] = (buyer, tid[3:7]) not in rated_pairs and (buyer, '') not in rated_pairs
            out[row['id']] = row
    return list(out.values()), {'labelled_contracts': len(labelled),
        'eligible_labelled_contracts': len(positives),
        'unknown_or_placeholder_buyer_contracts': len(labelled) - len(positives),
        'labelled_tenders': len({r['procedureId'] for r in labelled}),
        'labelled_buyers': len(buyers), 'buyer_years': sum(bool(year) for _, year in pairs),
        'all_year_listings': sum(not year for _, year in pairs),
        'candidate_source': 'feed index' if index_dir else 'site search', 'listing_gaps': gaps, 'listed_candidates': len(candidates), 'inspected_candidates': inspected,
        'uncached_candidates': uncached, 'comparison_contracts': len(out),
        'history_only_contracts': sum(bool(r.get('history_only')) for r in out.values()),
        'reference_buyers_4_buyer': len(references), 'reference_contracts_4_buyer': sum(map(len, references.values())),
        'candidate_scan_truncated': bool(sample and len(ordered) > sample)}


def load_rating_rows(features, temp, direct=False):
    # Only the procedure exclusion is bypassed for the separate direct arm. The shared
    # loader still applies exactly its existing labels, finality and group assignment.
    payload = [{**r, 'procedure': None} for r in features
               if r.get('procedure') in pp.NON_COMPETITIVE and r.get('direct_comparison_eligible', True)] if direct else features
    if temp is None:
        fd = os.memfd_create('ukraine-pattern-statuses')
        try:
            with os.fdopen(os.dup(fd), 'w') as stream:
                json.dump(payload, stream, allow_nan=False)
            return pp.load_rows(Path('/proc/self/fd') / str(fd), None, ('collusion',))
        finally:
            os.close(fd)
    with tempfile.TemporaryDirectory(prefix='ukraine-pattern-', dir=temp) as tmp:
        path = Path(tmp) / 'statuses.json'
        path.write_text(json.dumps(payload, allow_nan=False))
        return pp.load_rows(path, None, ('collusion',))


def rate(features, values, cases, keep, variant, temp, progress):
    rows, skipped = load_rating_rows(features, temp)
    direct, _ = load_rating_rows(features, temp, direct=True)
    if variant == 'one per case':
        rows = [r for r in rows if 'comparison' in r['groups'] or r['id'] in keep]
        direct = [r for r in direct if 'comparison' in r['groups'] or r['id'] in keep]
    buyers = {r['buyer'] for r in direct if 'combined' in r['groups']}
    direct = [r for r in direct if 'combined' in r['groups'] or r['buyer'] in buyers]
    for r in rows + direct:
        r['case'] = cases[r['id']]
        r['checks'] = values[r['id']]
    results = []
    for key, name in CHECKS.items():
        progress('rating ' + variant + ' / ' + key)
        eligible = direct if key in DIRECT_CHECKS else rows
        result = {'candidate': key + ' ' + name, 'range': None, 'cv_accepted': None,
                  'population': 'direct awards, same buyers' if key in DIRECT_CHECKS else 'competitive awards',
                  'labelled_rows': sum('combined' in r['groups'] for r in eligible),
                  'comparison_rows': sum('comparison' in r['groups'] for r in eligible)}
        if key in DIRECT_CHECKS and not all(any(g in r['groups'] for r in eligible)
                                             for g in ('combined', 'comparison')):
            result['skip'] = 'No eligible labelled direct awards' if not buyers else 'No cached same-buyer comparison direct awards'
            results.append(result)
            continue
        if key in BINARY:
            rated_rows = [dict(r, checks={key: {'status': cand.status(r['checks'][key])}}) for r in eligible]
            res = pp.analyse(rated_rows, key)
            result.update(all=res, decision=pp.decide(res))
        else:
            d = curves.Data(eligible, key)
            result.update(labelled_known=int(d.lab.sum()), comparison_known=int((~d.lab).sum()), cases=d.nc)
            if not d.lab.any() or not (~d.lab).any():
                result['skip'] = UNAVAILABLE.get(key, 'No known values in both eligible groups')
                results.append(result)
                continue
            # Same comparison-percentile grid and nested acceptance gate as korea-curves.curve.
            pct = np.unique(np.quantile(d.comp_x, np.arange(1, 100) / 100))
            cell, ncell = d.cells(pct), len(pct) + 1
            with np.errstate(divide='ignore', invalid='ignore'):
                matrix, folds = curves.cv_range(d, cell, ncell)
                if sum(f is not None for f in folds) < 2 or not np.isfinite(matrix).any():
                    result['skip'] = 'Fewer than two scorable folds or no eligible range'
                    results.append(result)
                    continue
                i, j = np.unravel_index(np.argmin(matrix), matrix.shape)
                choices = [curves.best_range(d, cell, ncell, mask=d.fold != k) for k in range(curves.FOLDS)]
                gains = np.array([np.log(2) - f[a, b] for f, (a, b) in zip(folds, choices) if f is not None])
                mean = float(gains.mean())
                se = float(gains.std(ddof=1) / np.sqrt(len(gains)))
            accepted = bool(np.isfinite(mean) and np.isfinite(se) and mean > se)
            lo = -math.inf if i == 0 else float(pct[i - 1])
            hi = math.inf if j == ncell else float(pct[j - 1])
            res = curves.rated(eligible, key, [('chosen', lo, hi)])[0]
            res['interval'] = [None if math.isinf(lo) else lo, None if math.isinf(hi) else hi]
            result.update(range=res['interval'], cv_accepted=accepted,
                          cv_gain=mean if math.isfinite(mean) else None,
                          cv_gain_se=se if math.isfinite(se) else None, scorable_folds=len(gains), all=res,
                          decision=pp.decide(res) if accepted else 'CV rejected; no points')
            if not accepted:
                res['decision_points'] = 0.0
        results.append(result)
    return rows, skipped, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', help='prefix for aggregate reports and hashed contract measures')
    parser.add_argument('--memory', action='store_true', help='with --sample: no files; reports to stdout')
    parser.add_argument('--sample', type=int, help='total rows, balanced by label; history restricted too')
    parser.add_argument('--cache', type=Path, default=base.CACHE)
    parser.add_argument('--fetch', type=int, default=0, metavar='N',
                        help='fetch up to N uncached Prozorro pages (1 request/s, cached for later offline runs); default offline')
    parser.add_argument('--temp', type=Path, default=Path.home() / '.cache/contract-signals/spill')
    parser.add_argument('--status', type=Path, help='default: --temp/ukraine-pattern-checks-status.json')
    parser.add_argument('--interval', type=float, help='seconds between Prozorro requests with --fetch (default: the fetcher\'s 1 s)')
    parser.add_argument('--workers', type=int, default=1, help='parallel Prozorro requests for the direct-arm prefetch (with --fetch; --interval applies per worker overall)')
    parser.add_argument('--feed-index', type=Path, help='direct-award candidates from tools/fetch-prozorro-feed-index.py output')
    args = parser.parse_args()
    if args.sample is not None and args.sample <= 0:
        parser.error('--sample must be positive')
    if args.memory and not args.sample:
        parser.error('--memory requires --sample')
    if not args.memory and not args.out:
        parser.error('--out is required unless --memory is used')
    args.temp = args.temp.expanduser().resolve()
    if not args.memory:
        if args.temp == Path('/tmp') or Path('/tmp') in args.temp.parents:
            parser.error('--temp must be disk-backed, outside /tmp')
        args.temp.mkdir(parents=True, exist_ok=True)
        args.status = args.status or args.temp / 'ukraine-pattern-checks-status.json'
        args.status.parent.mkdir(parents=True, exist_ok=True)
        prefix = Path(args.out).expanduser()
        prefix.parent.mkdir(parents=True, exist_ok=True)
    else:
        args.temp = None
    started = time.monotonic()
    cohort = json.loads(gzip.open(base.LABELS / 'ukraine-amcu-plus-linked-cohort.json.gz').read())['rows']
    total_cohort = len(cohort)
    if args.fetch:
        # Fill the cache for the direct-award comparison (2026-11-14: 2,217 same-buyer candidates, none cached).
        fetcher = vc.bc.Fetcher(args.cache, budget=0, network=True, prior=0, opener=vc.opener)  # search answers POST only
        fetcher.budget = fetcher.requests + args.fetch   # the cache's request counter is cumulative
        if args.interval:
            fetcher.min_interval = args.interval
    else:
        fetcher = vc.bc.Fetcher(args.cache, budget=0, network=False, prior=0, opener=vc.opener)
    last_update = 0.0
    def discovery_progress(phase, done, total, error=None):
        nonlocal last_update
        elapsed = time.monotonic() - started
        status = {'done': done, 'total': total, 'rate_rows_per_second': round(done / elapsed, 2),
                  'ETA_seconds': round((total - done) * elapsed / done) if done else None,
                  'phase': phase, 'last_error': error}
        if not args.memory:
            args.status.write_text(json.dumps(status))
        elif elapsed - last_update >= 30:
            print(json.dumps(status), file=sys.stderr, flush=True)
            last_update = elapsed
    comparisons, direct_counts = direct_comparisons(cohort, fetcher, args.sample, discovery_progress, args.feed_index, args.workers)
    existing = {r['id'] for r in cohort}
    cohort += [r for r in comparisons if r['id'] not in existing]
    cases = case_groups(cohort)  # Merge all case links before sampling.
    rows = cohort
    if args.sample:
        buckets = [[r for r in rows if (r['label'] == 'collusion') == positive] for positive in (True, False)]
        shared = set(r.get('buyerId') for r in buckets[0]) & set(r.get('buyerId') for r in buckets[1])
        # Sampling design only: four shared buyers supply history in an inexpensive smoke run.
        buyers = sorted(shared, key=digest)[:4]
        for bucket in buckets:
            bucket.sort(key=lambda r: digest(r['id']))
            preferred = [[r for r in bucket if r.get('buyerId') == b] for b in buyers]
            first = [v[i] for i in range(max(map(len, preferred), default=0)) for v in preferred if i < len(v)]
            chosen = {r['id'] for r in first}
            bucket[:] = first + [r for r in bucket if r['id'] not in chosen]
            direct = [r for r in bucket if r.get('procedure') in pp.NON_COMPETITIVE]
            competitive = [r for r in bucket if r.get('procedure') not in pp.NON_COMPETITIVE]
            bucket[:] = [v[i] for i in range(max(len(direct), len(competitive)))
                         for v in (direct, competitive) if i < len(v)]
        rows = [r for pair in zip(*buckets) for r in pair][:args.sample]
        if len(rows) < min(args.sample, len(cohort)):
            ids = {r['id'] for r in rows}
            rows += [r for b in buckets for r in b if r['id'] not in ids][:args.sample - len(rows)]
    del cohort
    keep = {r['id'] for r in json.loads((base.LABELS / 'ukraine-amcu-one-per-case-candidate-features.json').read_text())}
    register = json.loads(gzip.open(related.SNAPSHOT / 'extract.json.gz').read())
    records, unavailable, raw_count = [], 0, 0
    def progress(phase, done=None, error=None):
        done = len(records) if done is None else done
        elapsed = time.monotonic() - started
        status = {'done': done, 'total': len(rows), 'phase': phase,
            'rate_rows_per_second': round(done / elapsed, 2),
            'ETA_seconds': round((len(rows) - done) * elapsed / done) if done and phase == 'raw features' else None,
            'last_error': error}
        if not args.memory:
            args.status.write_text(json.dumps(status))
    progress('starting')
    for row in rows:
        # Read each cache response sequentially; no database, HTTP, SSH or cache writes.
        response = fetcher.fetch(vc.bc.tender_url(row['procedureId']))
        tender = json.loads(response['body'])['data'] if response and response['status'] == 200 else None
        if tender is None:
            unavailable += 1
        else:
            raw_count += 1
        r = slim(row, tender, register)
        r['event'] = (row['procedureId'], row.get('lotId'))
        records.append(r)
        progress('raw features', error='uncached tender' if tender is None else None)
    del register
    progress('history')
    add_history(records)
    features = [{**{k: row.get(k) for k in ('id', 'procedure', 'label', 'finality')},
                 'buyerId': digest(row.get('buyerId') or row['id']),
                 'direct_comparison_eligible': (bool(row.get('buyerId')) and row['buyerId'] != '00000000'
                                                and not row.get('history_only')),
                 'checks': {}} for row in rows]
    values = {row['id']: record['checks'] for row, record in zip(rows, records)}
    report = [f'# Ukraine investigator patterns — {"SAMPLE" if args.sample else "full cohort"}',
        f'Input: {len(rows)} rows (original cohort {total_cohort}); {raw_count} cached tender reads; {unavailable} unavailable. '
        'Observed history restricted to input rows. Sample results prove execution only. '
        'Checks 4/7a/7b/8 use a separate same-buyer direct-award comparison. Unknown is never zero. '
        'Ranges use comparison percentiles and nested case/buyer-held-out CV; LR uses existing buyer weighting and bootstrap. '
        'No second range requested: no demonstrated need. Null range bounds mean open ends.']
    report.append('Direct comparison coverage: ' + json.dumps(direct_counts, sort_keys=True))
    output = {'direct_comparison': direct_counts, 'plan': PLAN, 'sample': args.sample, 'input_rows': len(rows), 'cohort_rows': total_cohort,
              'raw_reads': raw_count, 'raw_unavailable': unavailable, 'unavailable_patterns': UNAVAILABLE,
              'measures': [{'contract_hash': digest(row['id']), 'values': record['checks']}
                           for row, record in zip(rows, records)], 'results': {}}
    for variant in ('all tenders', 'one per case'):
        rated_rows, skipped, results = rate(features, values, cases, keep, variant, args.temp, progress)
        if not args.memory:
            # Local research dump (hashed ids, buyer hashes, case keys, rotation measures) for control analyses.
            with gzip.open(f"{prefix}-rows-{variant.replace(' ', '-')}.jsonl.gz", 'wt') as fh:
                for r in rated_rows:
                    fh.write(json.dumps({'id': digest(r['id']), 'groups': sorted(r['groups']), 'buyer': r['buyer'],
                                         'case': str(r.get('case')), 'weight': r.get('weight'),
                                         'checks': {k: v for k, v in r['checks'].items()
                                                    if k.startswith(('57', '_', '15', '9-offers'))}}, default=str) + '\n')
        npos = sum('combined' in r['groups'] for r in rated_rows)
        ncomp = sum('comparison' in r['groups'] for r in rated_rows)
        direct_result = next(r for r in results if r['candidate'].startswith('4 '))
        report.append(f"Direct arm: {direct_result['labelled_rows']} labelled, {direct_result['comparison_rows']} comparison.")
        report += [f'## {variant}: {npos} labelled, {ncomp} comparison; direct rows excluded from competitive arm: {sum(skipped.values())}',
                   '| Measure | Chosen [a, b) | CV accepts | Labelled share | Comparison share | LR [95%] |',
                   '|---|---|---|---|---|---|']
        def share(a, g):
            v = a[g]
            return f"{v['rate']:.1%} ({v['tender_hits']}/{v['tenders']})" if v['buyers'] else 'NA'
        for result in results:
            a = result.get('all')
            if not a:
                report.append(f"| {result['candidate']} | unavailable | NA | NA | NA | {result['skip']} |")
                continue
            interval = ('binary' if result['range'] is None else
                        '[' + ', '.join(str(v) if v is not None else side for v, side in zip(result['range'], ('-inf', 'inf'))) + ')')
            ci = f" [{a['lr_ci'][0]}, {a['lr_ci'][1]}]" if a.get('lr_ci') else ''
            report.append(f"| {result['candidate']} | {interval} | {result['cv_accepted']} | "
                          f"{share(a, 'combined')} | {share(a, 'comparison')} | {a['lr_shrunk']}{ci} |")
        output['results'][variant] = {'labelled': npos, 'comparison': ncomp, 'skipped': skipped, 'checks': results}
    output['elapsed_seconds'] = round(time.monotonic() - started, 2)
    report.append(f"Elapsed: {output['elapsed_seconds']} seconds. Contract measures contain hashes only.")
    if not args.memory:
        Path(str(prefix) + '.md').write_text('\n'.join(report) + '\n')
        Path(str(prefix) + '.json').write_text(json.dumps(output, indent=2, allow_nan=False) + '\n')
    progress('complete')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
