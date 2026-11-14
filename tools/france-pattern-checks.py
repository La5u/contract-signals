#!/usr/bin/env python3
"""Offline investigator checks, using France's existing label loader and rater.

--sample N retains N linked buyers and their complete downloaded histories.
Outputs contain aggregate statistics only. Temporary files contain IDs and measures,
never organisation/person names, contacts, addresses, or contract descriptions.
"""
from collections import Counter
import argparse
import ast
import datetime as dt
import gzip
import hashlib
import sys
import importlib.util
import inspect
import json
import resource
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import tempfile
import time
from pathlib import Path

import duckdb

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path.home() / '.cache/contract-signals'
BASE = CACHE / 'france-admin'
NUMERIC = {
    '3a award estimate distance percentage points': 'p3a',
    '3b buyer mean estimate distance percentage points': 'p3',
    '4 direct price per month premium (proxy)': 'p4',
    '6 amendment change percent (proxy)': 'p6',
    '7a consecutive direct-award years': 'p7a',
    '7b same-day direct award count': 'p7b',
    '8 days since open win elsewhere (partial)': 'p8',
    '17 days since design contract (partial)': 'p17',
    '9b prior minus current bidders (proxy)': 'p9b',
    '13 supplier age months (partial)': 'p13',
    '22 buyer missing-field share': 'p22',
}
BINARY = {
    '1 direct after unsuccessful procedure (partial)': 'p1',
    '8 direct exclusivity ground (partial)': 'p8_ground',
    '18 shared address and reverse subcontract': 'p18',
    '9a competition to direct (proxy)': 'p9a',
    '20 signing before award (partial)': 'p20',
}
UNAVAILABLE = {
    2: 'No linked same-scope failed-round estimate series; BOAMP estimates alone do not establish a failed-round chain.',
    5: 'No item-level prices/markups or complete competing-supplier quotes (nor repeated losing-bid price vectors).',
    10: 'No two lowest individual bids; BOAMP lower/higher tender amounts are extremes, not the second-lowest bid.',
    11: 'No complete losing-bidder identities and bids over time.',
    12: 'No downloaded tender specification clauses linked to the repeated single-offer contracts; objet is not a specification.',
    14: 'No dated French exclusion register linked to supplier IDs; no payment dates.',
    15: 'No cheaper bid amounts and disqualification statuses; rank and highest/lowest amounts are insufficient.',
    16: 'No matched tendered AND awarded line quantities; BOAMP estimated quantities alone are insufficient.',
    19: 'No full bidder contact/address/staff roster; BOAMP organisation contacts describe award-side parties.',
    21: 'No independent lot-linked upheld-complaint outcome. Appeal counts are not outcomes; using the court labels as a check would be circular.',
}


def load_pipeline():
    spec = importlib.util.spec_from_file_location('france_existing', ROOT / 'tools/france-label-checks.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def adapted_rate(module):
    """Change only check registration in the original rate function.

    Its contract/cohort loading, finality/class/link weights, buyer-weighted
    rates, bootstrap intervals, and case-held-out range code execute unchanged.
    AST registration avoids copying the embedded (non-exported) label loader.
    Fail closed if the original function's registration layout changes.
    """
    tree = ast.parse(inspect.getsource(module.rate))
    replacements = {
        'numeric': NUMERIC, 'binary': BINARY, 'counts': {}, 'derived': {},
        'variants': ['main', 'comparison C', 'pending w=0', 'pending w=1', 'A1+A2 alone'],
    }
    seen = set()
    for node in tree.body[0].body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in replacements:
                node.value = ast.parse(repr(replacements[target.id]), mode='eval').body
                seen.add(target.id)
    if seen != replacements.keys():
        raise RuntimeError('France rate registration changed; review adapter before running')
    # Remove the hard-coded supplier-category registrations and their names.
    # These are registrations too, rather than label or statistical logic.
    class Registration(ast.NodeTransformer):
        def visit_For(self, node):
            if isinstance(node.target, ast.Name) and node.target.id == 'cat':
                return None
            return self.generic_visit(node)

        def visit_Assign(self, node):
            if any(isinstance(t, ast.Name) and t.id == 'names' for t in node.targets):
                node.value = ast.parse('list(numeric) + list(binary)', mode='eval').body
            if any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                   and t.value.id == 'sections' and isinstance(t.slice, ast.Constant)
                   and t.slice.value == 'unavailable' for t in node.targets):
                node.value = ast.parse(repr([{'check': str(k), 'skip': v}
                                             for k, v in UNAVAILABLE.items()]), mode='eval').body
            return self.generic_visit(node)
    tree = Registration().visit(tree)
    namespace = dict(module.__dict__)
    exec(compile(ast.fix_missing_locations(tree), str(ROOT / 'tools/france-label-checks.py'), 'exec'), namespace)
    return namespace['rate']


def many(value):
    return value if isinstance(value, list) else [value] if value else []


def text(value):
    return value.get('#text') if isinstance(value, dict) else value


def at(value, *keys):
    for key in keys:
        value = value.get(key, {}) if isinstance(value, dict) else {}
    return value


def day(value):
    try:
        return dt.date.fromisoformat(str(text(value))[:10])
    except ValueError:
        return None


def euro(value):
    if not isinstance(value, dict) or value.get('@currencyID') != 'EUR':
        return None
    try:
        n = float(text(value))
        return n if 0 < n < float('inf') else None
    except (TypeError, ValueError):
        return None


def siren(value):
    value = str(text(value) or '')
    return value[:9] if value.isascii() and value.isdigit() and len(value) == 14 else None


def rounded_euro(value):
    try:
        n = Decimal(str(value))
        return int(n.quantize(Decimal('1'), rounding=ROUND_HALF_UP)) if n.is_finite() and n > 0 else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def labelled_ids(args):
    """Execute the existing France loader through its finality validation only."""
    module = load_pipeline()
    tree = ast.parse(inspect.getsource(module.rate))
    body = tree.body[0].body
    stop = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'actions' for t in n.targets))
    tree.body[0].body = body[:stop] + [ast.parse('return linked, fin').body[0]]
    namespace = dict(module.__dict__)
    exec(compile(ast.fix_missing_locations(tree), str(ROOT/'tools/france-label-checks.py'), 'exec'), namespace)
    linked, fin = namespace['rate'](None, args.links, args.finality, 'irregular-award', None)
    return {x['uid'] for x in linked if x['class'] in ('A1', 'A2', 'A3')
            and fin[x['ruling']]['status'] != 'overturned'
            and float(fin[x['ruling']]['w']) * float(x['class_probability'] or 0)
                * float(x['probability'] or 0) > 0}


def eforms(n):
    """Exact contract -> winning tender -> result -> lot chain; no text inference."""
    ext = at(n, 'ext:UBLExtensions', 'ext:UBLExtension', 'ext:ExtensionContent', 'efext:EformsExtension')
    nr = ext.get('efac:NoticeResult') or {}
    orgs = {text(at(o, 'efac:Company', 'cac:PartyIdentification', 'cbc:ID')):
            o['efac:Company'] for o in many(at(ext, 'efac:Organizations', 'efac:Organization'))}
    buyers = set()
    for party in many(n.get('cac:ContractingParty')):
        ref = text(at(party, 'cac:Party', 'cac:PartyIdentification', 'cbc:ID'))
        for legal in many(orgs.get(ref, {}).get('cac:PartyLegalEntity')):
            buyer = str(text(legal.get('cbc:CompanyID')) or '')
            if buyer.isdigit() and len(buyer) == 14:
                buyers.add(buyer)
    tenders = {text(t.get('cbc:ID')): t for t in many(nr.get('efac:LotTender'))}
    lots = {text(l.get('cbc:ID')): l for l in many(n.get('cac:ProcurementProjectLot'))}
    results = many(nr.get('efac:LotResult'))
    parties = {text(t.get('cbc:ID')): t for t in many(nr.get('efac:TenderingParty'))}
    codes = {text(t.get('cbc:ProcessReasonCode')) for t in
             many(at(n, 'cac:TenderingProcess', 'cac:ProcessJustification'))}
    known_codes = codes & {'exclusive','technical','other-exclusive','unsuitable','irregular',
                           'urgency','contest','additional','repetition','existing','below-thres','false'}
    failed = bool(codes & {'unsuitable','irregular'}) if known_codes else None
    exclusive = bool(codes & {'exclusive','technical','other-exclusive'}) if known_codes else None
    def entity(ref):
        org = orgs.get(ref, {})
        legal = many(org.get('cac:PartyLegalEntity'))
        ids = {str(text(t.get('cbc:CompanyID')) or '') for t in legal}
        ids.discard('')
        country = str(text(at(org, 'cac:PostalAddress', 'cac:Country', 'cbc:IdentificationCode')) or '')
        ident = hashlib.sha256((country+'|'+next(iter(ids))).encode()).hexdigest() if len(ids)==1 else None
        address = at(org, 'cac:PostalAddress')
        street = str(text(address.get('cbc:StreetName')) or '')
        extra = str(text(address.get('cbc:AdditionalStreetName')) or '')
        post = str(text(address.get('cbc:PostalZone')) or '')
        normalized = '|'.join(' '.join(t.casefold().split()) for t in (street,extra,post,country))
        addr = hashlib.sha256(normalized.encode()).hexdigest() if street and post and country else None
        return ident, addr
    for contract in many(nr.get('efac:SettledContract')):
        reference = text(at(contract, 'efac:ContractReference', 'cbc:ID'))
        tid = text(at(contract, 'efac:LotTender', 'cbc:ID'))
        matched = [r for r in results if any(text(t.get('cbc:ID')) == tid
                   for t in many(r.get('efac:LotTender')))]
        if tid not in tenders or len(matched) != 1:
            continue
        result, tender = matched[0], tenders[tid]
        lot_id = text(at(result, 'efac:TenderLot', 'cbc:ID'))
        if lot_id not in lots:
            continue
        lot = lots[lot_id]
        estimate = euro(at(lot, 'cac:ProcurementProject', 'cac:RequestedTenderTotal',
                           'cbc:EstimatedOverallContractAmount'))
        # eForms BT-720-Tender (Tender Value): value excluding VAT. Its
        # eForms binding is PayableAmount, despite the generic UBL field name;
        # do not substitute result/framework/procedure totals or invoice totals.
        amount = euro(at(tender, 'cac:LegalMonetaryTotal', 'cbc:PayableAmount'))
        # No multiple winners, framework maximums or procedure totals.
        unique = len(many(result.get('efac:LotTender'))) == 1
        framework = text(contract.get('efbc:ContractFrameworkIndicator'))
        ratio = amount / estimate if estimate and amount and unique and not result.get(
            'efac:FrameworkAgreementValues') and str(framework).lower() not in ('true', '1') else None
        signed, awarded = day(contract.get('cbc:IssueDate')), day(contract.get('cbc:AwardDate'))
        bad_date = signed < awarded if signed and awarded else None
        party = parties.get(text(at(tender, 'efac:TenderingParty', 'cbc:ID')), {})
        winners = many(party.get('efac:Tenderer'))
        winner_ids = [siren(legal.get('cbc:CompanyID')) for winner in winners
                      for legal in many(orgs.get(text(winner.get('cbc:ID')), {}).get('cac:PartyLegalEntity'))]
        winner = winner_ids[0] if len(winners) == 1 and len(winner_ids) == 1 else None
        subrows = many(party.get('efac:SubContractor'))
        pairs = []
        for sub in subrows:
            main_id, main_addr = entity(text(at(sub, 'efac:MainContractor', 'cbc:ID')))
            sub_id, sub_addr = entity(text(sub.get('cbc:ID')))
            if not all((main_id,main_addr,sub_id,sub_addr)):
                pairs.append(None)
            elif main_id != sub_id:
                pairs.append((main_id,sub_id,main_addr==sub_addr))
        yield dict(buyers=sorted(buyers), reference=reference, winner=winner,
                   join_amount=amount if unique else None, join_date=str(awarded or signed) if awarded or signed else None, ratio=ratio,
                   bad_date=bad_date, failed=failed, exclusive=exclusive,
                   amount=amount, estimate=estimate, signed=str(signed) if signed else None,
                   awarded=str(awarded) if awarded else None, ground=bool(known_codes) or None,
                   unsuccessful=None, subcontracting=True if subrows else None, pairs=pairs)


def legacy(n):
    """Legacy XML-to-JSON keys only; a decision is a lot/contract outcome."""
    if 'MAPA' in n or 'DSP' in n:
        yield from legacy_wrapped(n)
        return
    ident = at(n, 'IDENTITE') or {}
    buyer = str(text(ident.get('CODE_IDENT_NATIONAL')) or '')
    buyers = [buyer] if buyer.isdigit() and len(buyer) == 14 else []
    annexes = [n[k] for k in ('ANNEXE_D1', 'ANNEXE_D2', 'ANNEXE_D4')
               if isinstance(n.get(k), dict)]
    failed_keys = {'INFRUCTUEUX_OUVERTE', 'INFRUCTUEUX_RESTREINTE', 'INFRUCTUEUX'}
    exclusive_keys = {'PROPRIETE_INTELLECTUELLE', 'RAISONS_TECHNIQUES', 'RAISONS_EXCLUSIVITES'}
    other_keys = {'HORS_SCOPE', 'LAUREATS_CONCOURS', 'MARCHE_COMPLEMENTAIRE',
                  'PRESTATIONS_IDENTIQUES', 'RAISONS_ARTISTIQUES', 'RECHERCHE', 'URGENCE_IMPERIEUSE'}
    codes = set().union(*(set(a) for a in annexes)) & (failed_keys | exclusive_keys | other_keys)
    award = at(n, 'ATTRIBUTION') or {}
    for decision in many(award.get('DECISION')):
        if not isinstance(decision, dict):
            continue
        info = at(decision, 'RENSEIGNEMENT') or {}
        if isinstance(info, list):
            # Multiple award details have no explicit winner/detail IDs. Do not
            # zip parallel arrays or guess which amount belongs to this lot.
            info = {}
        # Legacy award section V.2.4: contract/lot value excluding VAT.
        # MONTANT is the awarded value, not MONTANT_MINI/MAXI or OFFRE_BASSE.
        amount = legacy_euro(info.get('MONTANT'))
        estimate = legacy_euro(info.get('ESTIMATION_INITIALE'))
        framework = ('ACCORD_CADRE_OUI' in at(n, 'PROCEDURE', 'AVIS_IMPLIQUE') or
                     'ACCORD_CADRE' in at(n, 'PROCEDURE', 'TECH_ACHAT'))
        awarded = day(info.get('DATE_ATTRIBUTION'))
        holders = many(decision.get('TITULAIRE'))
        winner = siren(holders[0].get('CODE_IDENT_NATIONAL')) if len(holders) == 1 else None
        # NUM_MARCHE is the awarded contract number. REF_MARCHE is a procedure
        # reference and must never be silently substituted on multi-lot awards.
        yield dict(buyers=buyers, reference=text(decision.get('NUM_MARCHE')),
                   winner=winner, join_amount=amount if 'ATTRIBUE' in decision else None,
                   join_date=str(awarded) if awarded and 'ATTRIBUE' in decision else None,
                   ratio=amount/estimate if amount and estimate and not framework and
                         'ATTRIBUE' in decision and len(many(decision.get('TITULAIRE'))) == 1 else None,
                   amount=amount, estimate=estimate, signed=None,
                   awarded=str(awarded) if awarded else None, bad_date=None,
                   failed=bool(codes & failed_keys) if codes else None,
                   exclusive=bool(codes & exclusive_keys) if codes else None,
                   ground=True if codes else None,
                   unsuccessful=True if 'INFRUCTUEUX' in decision else
                                False if 'ATTRIBUE' in decision else None,
                   subcontracting=True if 'SOUSTRAITANCE_OUI' in info else
                                  False if 'SOUSTRAITANCE_NON' in info else None, pairs=[])


def legacy_wrapped(n):
    """Exact older MAPA/DSP structures; no free-text attribution parsing."""
    schema = 'MAPA' if 'MAPA' in n else 'DSP'
    award = at(n, schema, 'attribution', 'attribution') or {}
    outcomes = many(award.get('lotMarche')) if 'lotMarche' in award else [award]
    for lot in outcomes:
        result = at(lot, 'resultat') if schema == 'MAPA' else lot
        result = result or {}
        info = at(result, 'attribue' if schema == 'MAPA' else 'attributionOui') or {}
        values = at(info, 'montant' if schema == 'MAPA' else 'valeurs') or {}
        amount = euro({'@currencyID': values.get('@devise'), '#text':
                       values.get('valeur' if schema == 'MAPA' else 'montant')})
        estimate = euro({'@currencyID': values.get('@devise'),
                         '#text': values.get('estimationInitiale')}) if schema == 'DSP' else None
        awarded = day(info.get('dateAttribution')) if schema == 'DSP' else None
        # Neither wrapper supplies an exact buyer SIRET + awarded contract number.
        # Procedure references and free-text attributionMarche are not substitutes.
        yield dict(buyers=[], reference=None, winner=None, join_amount=None, join_date=None, amount=amount, estimate=estimate,
                   signed=None, awarded=str(awarded) if awarded else None,
                   ratio=None, bad_date=None, failed=None, exclusive=None, ground=None,
                   unsuccessful=True if 'infructueux' in result or
                       'procedureInfructueuse' in at(result, 'attributionNon') else
                       False if info else None,
                   subcontracting=True if 'sousTraitanceOui' in info else
                       False if 'sousTraitanceNon' in info else None, pairs=[])


def notice_schema(n):
    return ('eForms' if 'EFORMS' in n else next(
        (key for key in ('MAPA', 'DSP', 'FNSimple') if key in n), 'legacy'))


def legacy_euro(value):
    if not isinstance(value, dict) or value.get('@DEVISE') != 'EUR':
        return None
    return euro({'@currencyID': 'EUR', '#text': text(value)})


def notices(path, con, work, progress=None):
    """Read and release one month at a time; spill only hashes, IDs and measures.

    Aggregation and reverse subcontract joins use bounded DuckDB memory rather
    than a Python dictionary of the national history. Inventory precedes buyer
    filtering: sample mode reports corpus parsing coverage, not labelled coverage.
    """
    path = path.expanduser()
    files = sorted(path.glob('[0-9][0-9][0-9][0-9]-[0-9][0-9].json.gz')) if path.is_dir() else [path]
    if not files:
        raise ValueError('No monthly BOAMP files')
    stats = {}
    con.execute('CREATE TEMP TABLE notice(nid VARCHAR, buyer VARCHAR, reference VARCHAR, winner VARCHAR, amount BIGINT, award_date DATE, schema VARCHAR, year VARCHAR, ratio DOUBLE, bad_date BOOLEAN, failed BOOLEAN, exclusive BOOLEAN, related BOOLEAN)')
    con.execute('CREATE TEMP TABLE notice_pairs(nid VARCHAR, buyer VARCHAR, contract_key VARCHAR, main VARCHAR, sub VARCHAR, same BOOLEAN)')
    selected = {r[0] for r in con.execute('SELECT acheteur_id FROM buyers').fetchall()}
    for index, file in enumerate(files):
        rows, pairs = [], []
        with gzip.open(file, 'rt', encoding='utf-8') as stream:
            records = json.load(stream)['records']
        for record_index, record in enumerate(records):
            year = file.name[:4] if path.is_dir() else str(record.get('dateparution', 'unknown'))[:4]
            schema, stat = 'unknown', None
            try:
                raw = record.get('donnees')
                n = json.loads(raw) if isinstance(raw, str) else raw
                schema = notice_schema(n)
                stat = stats.setdefault(year, {}).setdefault(schema, Counter())
                stat['notices_read'] += 1
                parser = eforms(n['EFORMS']['ContractAwardNotice']) if schema == 'eForms' else legacy(n)
                parsed = False
                for outcome, row in enumerate(parser):
                    parsed = True
                    stat['lots_parsed'] += 1
                    for field in ('amount', 'estimate', 'signed', 'awarded', 'ratio', 'failed',
                                  'exclusive', 'ground', 'unsuccessful', 'subcontracting'):
                        stat[field] += row[field] is not None
                    stat['buyer'] += bool(row['buyers'])
                    stat['reference'] += bool(row['reference'])
                    stat['linkable_lots'] += bool(row['reference'] and row['buyers'])
                    # Each publication/outcome is a separate BOAMP entity. Repeated
                    # publications therefore make a key ambiguous, never a tie-break.
                    nid = hashlib.sha256(f'{file.name}|{record_index}|{outcome}'.encode()).hexdigest()
                    reference = hashlib.sha256(str(row['reference']).encode()).hexdigest() if row['reference'] else None
                    for buyer in row['buyers']:
                        # Preserve reverse-relationship evidence across all buyers,
                        # including buyers outside the sampled DECP histories.
                        for pair in row['pairs']:
                            pairs.append((nid, buyer, reference or nid, pair[0] if pair else None,
                                          pair[1] if pair else None, pair[2] if pair else None))
                        if buyer not in selected:
                            continue
                        rows.append((nid, buyer, reference, row['winner'], rounded_euro(row['join_amount']),
                                     row['join_date'], schema, year, row['ratio'], row['bad_date'],
                                     row['failed'], row['exclusive'], None))
                stat['notices_parsed'] += parsed
            except (KeyError, TypeError, ValueError, AttributeError):
                stat = stat if stat is not None else stats.setdefault(year, {}).setdefault(schema, Counter())
                stat['parse_errors'] += 1
        for table, values in (('notice', rows), ('notice_pairs', pairs)):
            if values:
                cols = list(zip(*values))
                con.execute(f"INSERT INTO {table} SELECT " + ','.join('unnest(?)' for _ in cols),
                            [list(c) for c in cols])
        del records, rows, pairs
        record = n = raw = None
        if progress:
            progress(index+1, len(files))
    con.execute("""UPDATE notice SET related=r.related FROM (
        SELECT p.nid,p.buyer, CASE WHEN bool_or(p.same AND EXISTS(
          SELECT 1 FROM notice_pairs q WHERE q.main=p.sub AND q.sub=p.main
            AND (q.buyer<>p.buyer OR q.contract_key<>p.contract_key))) THEN true
          WHEN bool_and(p.main IS NOT NULL AND p.sub IS NOT NULL AND p.same IS NOT NULL)
          THEN false END related FROM notice_pairs p GROUP BY p.nid,p.buyer
        ) r WHERE notice.nid=r.nid AND notice.buyer=r.buyer""")
    con.execute('DROP TABLE notice_pairs')
    return stats


def link_notices(con):
    """Uniqueness is checked on complete sides before excluding earlier links."""
    con.execute('CREATE TEMP TABLE notice_links(uid VARCHAR, nid VARCHAR, buyer VARCHAR, tier INTEGER)')
    for tier, fields in enumerate((('reference',), ('winner', 'amount'), ('winner', 'award_date')), 1):
        keys = ['buyer', *fields]
        columns = ','.join(keys)
        present = ' AND '.join(f'{k} IS NOT NULL' for k in keys)
        con.execute(f"""INSERT INTO notice_links
          WITH d AS (SELECT *,count(*) OVER(PARTITION BY {columns}) multiplicity
                     FROM decp_keys WHERE {present}),
               n AS (SELECT *,count(*) OVER(PARTITION BY {columns}) multiplicity
                     FROM notice WHERE {present}),
               candidates AS (SELECT d.uid,n.nid,d.buyer,
                   count(*) OVER(PARTITION BY d.uid) dc,
                   count(*) OVER(PARTITION BY n.nid) nc
                 FROM d JOIN n USING({columns})
                 WHERE d.multiplicity=1 AND n.multiplicity=1)
          SELECT uid,nid,buyer,{tier} FROM candidates c WHERE dc=1 AND nc=1
            AND NOT EXISTS(SELECT 1 FROM notice_links l WHERE l.uid=c.uid OR l.nid=c.nid)""")


def link_counts(con, args, stats):
    labelled = labelled_ids(args)
    con.execute('CREATE TEMP TABLE positive_labels(uid VARCHAR)')
    if labelled:
        con.execute('INSERT INTO positive_labels SELECT unnest(?)', [sorted(labelled)])
    counts = con.execute('''SELECT l.tier,n.schema,n.year,count(DISTINCT l.uid),
          count(DISTINCT p.uid) FROM notice_links l JOIN base b USING(uid)
          JOIN notice n ON l.nid=n.nid AND l.buyer=n.buyer
          LEFT JOIN positive_labels p USING(uid) GROUP BY l.tier,n.schema,n.year ORDER BY ALL''').fetchall()
    by_key = {(t,s,y): (n,p) for t,s,y,n,p in counts}
    known = dict(zip(('linked_contracts', 'known_estimate_contracts', 'known_date_contracts'),
        con.execute('''SELECT count(*),count(n.ratio),count(n.bad_date)
            FROM notice_links l JOIN base b USING(uid)
            JOIN notice n ON l.nid=n.nid AND l.buyer=n.buyer''').fetchone()))
    return dict(**known, boamp_notices_read=sum(v.get('notices_read',0) for year in stats.values() for v in year.values()),
                boamp_by_year_schema=stats,
                links_by_tier_schema_year=[dict(tier=t,schema=s,year=y,linked_contracts=by_key.get((t,s,y),(0,0))[0],
                    linked_labelled_contracts=by_key.get((t,s,y),(0,0))[1])
                    for t in (1,2,3) for y in sorted(stats) for s in sorted(stats[y])],
                links_by_tier=[dict(tier=t, linked_contracts=sum(n for (tier,s,y),(n,p) in by_key.items() if tier==t),
                    linked_labelled_contracts=sum(p for (tier,s,y),(n,p) in by_key.items() if tier==t)) for t in (1,2,3)])


def prepare(con, args, work):
    con.from_parquet(str(args.measures_dir / 'measures.parquet')).create_view('m')
    con.from_parquet(str(args.measures_dir / 'measures-supplier.parquet')).create_view('supplier')
    con.from_parquet(str(args.decp)).create_view('decp')
    con.execute('CREATE TEMP TABLE linked_sample(uid VARCHAR)')
    # IDs only for choosing the smoke-test buyers. All actual label selection is
    # performed by the original France rate(), not by this sampler.
    with args.links.open(encoding='utf-8') as stream:
        ids = {x['uid'] for line in stream if line.strip() for x in [json.loads(line)] if x.get('uid')}
    if ids:
        con.executemany('INSERT INTO linked_sample VALUES (?)', [(uid,) for uid in sorted(ids)])
    limit = f' LIMIT {args.sample}' if args.sample else ''
    join = 'JOIN linked_sample USING(uid)' if args.sample else ''
    con.execute(f'''CREATE TEMP TABLE buyers AS SELECT DISTINCT acheteur_id FROM m
        {join} WHERE acheteur_id IS NOT NULL ORDER BY md5(acheteur_id)''' + limit)
    # Project only safe fields. All source Parquet reads are sequential scans;
    # sample mode keeps complete histories of the selected buyers.
    con.execute('''CREATE TEMP TABLE base AS WITH raw AS (
        SELECT uid, id, codeCPV, dateNotification, titulaire_typeIdentifiant,
            md5(lower(regexp_replace(trim(objet), '\\s+', ' ', 'g'))) title_hash,
            modification_id, titulaire_id, montant,
            row_number() OVER (PARTITION BY uid ORDER BY titulaire_id NULLS LAST,
                titulaire_typeIdentifiant NULLS LAST, montant NULLS LAST,
                dateNotification NULLS LAST) rn
        FROM decp WHERE modification_id=0 AND uid IS NOT NULL
            AND acheteur_id IN (SELECT acheteur_id FROM buyers)
    ) SELECT m.*, r.id reference, r.codeCPV cpv_code, r.dateNotification date,
        CASE WHEN upper(r.titulaire_typeIdentifiant)='SIRET'
             AND regexp_full_match(m.titulaire_id, '[0-9]{14}')
             THEN left(m.titulaire_id,9) END supplier_id,
        CASE WHEN r.title_hash <> md5('') THEN r.title_hash END title_hash
    FROM m JOIN raw r USING(uid) WHERE r.rn=1''')
    # Group every initial DECP contract for selected buyers, including contracts
    # absent from measures. No first-holder selection is used for link keys.
    con.execute('''CREATE TEMP TABLE decp_keys AS SELECT uid, acheteur_id buyer,
        CASE WHEN count(DISTINCT id)=1 THEN sha256(min(id)) END reference,
        CASE WHEN bool_and(coalesce(upper(titulaire_typeIdentifiant)='SIRET'
             AND regexp_full_match(titulaire_id,'[0-9]{14}'), false))
             AND count(DISTINCT left(titulaire_id,9))=1 THEN min(left(titulaire_id,9)) END winner,
        CASE WHEN count(DISTINCT montant)=1 AND min(montant)>0
             AND isfinite(min(montant)) THEN round(min(montant)) END amount,
        CASE WHEN count(DISTINCT dateNotification)=1 THEN min(dateNotification) END award_date
        FROM decp WHERE modification_id=0 AND uid IS NOT NULL
          AND acheteur_id IN (SELECT acheteur_id FROM buyers) GROUP BY uid,acheteur_id''')
    notice_stats = notices(args.boamp, con, work, args.notice_progress)
    link_notices(con)
    meta_links = link_counts(con, args, notice_stats)
    if args.join_counts_only:
        return None, meta_links
    con.execute('''CREATE TEMP TABLE joined AS SELECT b.*, s.supplier_age_months,
        n.ratio estimate_ratio, n.bad_date p20, n.failed, n.exclusive, n.related p18
        FROM base b LEFT JOIN supplier s USING(uid)
        LEFT JOIN notice_links l USING(uid)
        LEFT JOIN notice n ON l.nid=n.nid AND b.acheteur_id=n.buyer''')
    con.execute('''CREATE TEMP TABLE enriched AS
    WITH direct_years AS (
        SELECT DISTINCT acheteur_id, supplier_id, year FROM joined
        WHERE direct AND supplier_id IS NOT NULL AND year IS NOT NULL
    ), islands AS (
        SELECT *, year-row_number() OVER(PARTITION BY acheteur_id,supplier_id ORDER BY year) island
        FROM direct_years
    ), streaks AS (
        SELECT *, year-min(year) OVER(PARTITION BY acheteur_id,supplier_id,island)+1 streak
        FROM islands
    ), contested AS (
        SELECT supplier_id,title_hash,cpv_division,median(montant/duree_mois) monthly
        FROM joined WHERE direct=false AND montant>0 AND duree_mois>0
            AND supplier_id IS NOT NULL AND title_hash IS NOT NULL AND cpv_division IS NOT NULL
        GROUP BY ALL
    ), previous AS (
        SELECT uid,
            lag(direct) OVER w prev_direct,
            lag(bid_count) OVER w prev_bids,
            lag(date) OVER w prev_date
        FROM joined WHERE acheteur_id IS NOT NULL AND title_hash IS NOT NULL
            AND cpv_division IS NOT NULL AND date IS NOT NULL
        WINDOW w AS (PARTITION BY acheteur_id,title_hash,cpv_division ORDER BY date,uid)
    ), designs AS (
        SELECT DISTINCT acheteur_id,supplier_id,date FROM joined
        WHERE regexp_matches(cpv_code, '^71[23]2') AND supplier_id IS NOT NULL AND date IS NOT NULL
    )
    SELECT j.*,
        CASE WHEN j.direct IS NOT NULL AND j.failed IS NOT NULL THEN j.direct AND j.failed END p1,
        CASE WHEN j.direct IS NOT NULL AND j.exclusive IS NOT NULL
             THEN j.direct AND j.exclusive END p8_ground,
        CASE WHEN j.direct AND j.exclusive AND j.supplier_id IS NOT NULL
                  AND j.cpv_division IS NOT NULL AND j.date IS NOT NULL
             THEN date_diff('day', (SELECT max(o.date) FROM joined o
                WHERE o.supplier_id=j.supplier_id AND o.acheteur_id<>j.acheteur_id
                  AND o.cpv_division=j.cpv_division AND o.direct=false
                  AND regexp_matches(lower(o.procedure), 'appel d.offres ouvert')
                  AND o.date<=j.date), j.date) END p8,
        100.0*abs(estimate_ratio-1) p3a,
        avg(100.0*abs(estimate_ratio-1)) OVER(PARTITION BY j.acheteur_id) p3,
        CASE WHEN j.direct AND j.montant>0 AND j.duree_mois>0 AND c.monthly>0
            THEN 100.0*((j.montant/j.duree_mois)/c.monthly-1) END p4,
        amend_price_pct-100.0 p6,
        CASE WHEN j.direct IS NOT NULL AND j.supplier_id IS NOT NULL AND j.year IS NOT NULL
            THEN CASE WHEN j.direct THEN s.streak ELSE 0 END END p7a,
        CASE WHEN j.direct AND j.supplier_id IS NOT NULL AND j.date IS NOT NULL
                  AND count(*) FILTER(WHERE j.direct IS NULL)
                     OVER(PARTITION BY j.acheteur_id,j.supplier_id,j.date)=0
             THEN count(*) FILTER(WHERE j.direct)
                     OVER(PARTITION BY j.acheteur_id,j.supplier_id,j.date) END p7b,
        CASE WHEN j.direct IS NOT NULL AND p.prev_direct IS NOT NULL AND p.prev_date<j.date
             THEN j.direct AND NOT p.prev_direct END p9a,
        CASE WHEN j.bid_count>0 AND p.prev_bids>0 AND p.prev_date<j.date
             THEN p.prev_bids-j.bid_count END p9b,
        j.supplier_age_months p13,
        CASE WHEN j.cpv_division='45' AND j.supplier_id IS NOT NULL AND j.date IS NOT NULL
             THEN date_diff('day', (SELECT max(d.date) FROM designs d
                  WHERE d.acheteur_id=j.acheteur_id AND d.supplier_id=j.supplier_id
                  AND d.date<j.date), j.date) END p17
    FROM joined j LEFT JOIN streaks s ON j.acheteur_id=s.acheteur_id
        AND j.supplier_id=s.supplier_id AND j.year=s.year
    LEFT JOIN contested c ON j.supplier_id=c.supplier_id AND j.title_hash=c.title_hash
        AND j.cpv_division=c.cpv_division
    LEFT JOIN previous p USING(uid)''')
    # Row 22 needs raw offer missingness, not bid_count (which deliberately masks
    # direct awards). Replace this one aggregate using the selected initial rows.
    con.execute('''CREATE TEMP TABLE missing AS WITH firsts AS (
        SELECT acheteur_id, offresRecues, procedure, montant,
          row_number() OVER(PARTITION BY uid ORDER BY titulaire_id NULLS LAST,
             titulaire_typeIdentifiant NULLS LAST,montant NULLS LAST,dateNotification NULLS LAST) rn
        FROM decp WHERE modification_id=0 AND uid IS NOT NULL
          AND acheteur_id IN (SELECT acheteur_id FROM buyers)
    ) SELECT acheteur_id,avg(((offresRecues IS NULL)::INT+
        (procedure IS NULL OR trim(procedure)='')::INT+(montant IS NULL OR montant<=0)::INT)/3.0) p22
      FROM firsts WHERE rn=1 GROUP BY acheteur_id''')
    out = work / 'inputs'
    out.mkdir()
    con.execute('''COPY (SELECT e.*, x.p22 FROM enriched e
        LEFT JOIN missing x USING(acheteur_id)) TO ? (FORMAT PARQUET)''', [str(out / 'measures.parquet')])
    # The France loader expects this companion, even though p13 is already joined.
    con.execute('''COPY (SELECT uid FROM enriched) TO ? (FORMAT PARQUET)''',
                [str(out / 'measures-supplier.parquet')])
    meta = dict(zip(['contracts_in_history','buyers','known_estimate_contracts','known_date_contracts'],
        con.execute('SELECT count(*),count(DISTINCT acheteur_id),count(estimate_ratio),count(p20) FROM enriched').fetchone()))
    meta['boamp_notices_read'] = sum(v.get('notices_read',0) for year in notice_stats.values() for v in year.values())
    meta['boamp_by_year_schema'] = notice_stats
    meta['exact_notice_reference_keys'] = con.execute('SELECT count(*) FROM (SELECT DISTINCT buyer,reference FROM notice WHERE reference IS NOT NULL)').fetchone()[0]
    meta.update(meta_links)
    meta['known_checks_in_history'] = dict(zip(list(NUMERIC)+list(BINARY), con.execute(
        'SELECT '+','.join(f'count({col})' for col in list(NUMERIC.values())+list(BINARY.values()))+' FROM read_parquet(?)', [str(out/'measures.parquet')]).fetchone()))
    return out, meta


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--join-counts-only', action='store_true', help='in-memory join validation; requires --sample, no output files or spill')
    p.add_argument('--out', type=Path, help='output directory: results.md and results.json')
    p.add_argument('--sample', type=int, metavar='N', help='N linked buyers; complete histories, smoke test only')
    p.add_argument('--decp', type=Path, default=CACHE/'decp-national-2026-10-30/decp.parquet')
    p.add_argument('--measures-dir', type=Path, default=BASE/'measures-2026-11-01')
    p.add_argument('--links', type=Path, default=BASE/'links-2026-11-01/links.jsonl')
    p.add_argument('--finality', type=Path, default=BASE/'finality-2026-11-01/finality.jsonl')
    p.add_argument('--boamp', type=Path, default=CACHE/'france-boamp',
                   help='monthly BOAMP cache directory (default) or a single .json.gz file')
    p.add_argument('--temp', type=Path, default=CACHE/'spill')
    args = p.parse_args()
    if args.sample is not None and args.sample<1:
        p.error('--sample must be positive')
    if args.join_counts_only:
        if not args.sample:
            p.error('--join-counts-only requires --sample')
        args.notice_progress = None
        with duckdb.connect() as con:
            con.execute("SET threads=2")
            con.execute("SET memory_limit='3GB'")
            con.execute('SET temp_directory=?', [str(CACHE/'spill')])
            con.execute("SET max_temp_directory_size='0B'")
            _, meta = prepare(con, args, None)
        meta.update(sample_buyers=args.sample, smoke_test=True, join_counts_only=True)
        print(json.dumps(meta, indent=2))
        return
    if args.out is None:
        p.error('--out is required unless --join-counts-only')
    started = time.monotonic()
    args.temp = args.temp.expanduser()
    if not args.temp.resolve().is_relative_to((CACHE/'spill').resolve()):
        p.error('--temp must be under ~/.cache/contract-signals/spill')
    args.temp.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    def progress(done, phase, error=None):
        elapsed = time.monotonic()-started
        rate = done/elapsed if elapsed else 0
        (args.out/'status.json').write_text(json.dumps({
            'done': done, 'total': 3, 'phase': phase,
            'elapsed_seconds': round(elapsed,2), 'phases_per_second': round(rate,5),
            'eta_seconds': round((3-done)/rate,1) if rate else None,
            'last_error': error}, indent=2)+'\n')
    def notice_progress(done, total):
        elapsed = time.monotonic()-started
        rate = done/elapsed if elapsed else 0
        (args.out/'status.json').write_text(json.dumps(dict(
            done=done, total=total, phase='BOAMP monthly scan',
            elapsed_seconds=round(elapsed,2), months_per_second=round(rate,5),
            eta_seconds=round((total-done)/rate,1) if rate else None,
            last_error=None), indent=2)+'\n')
    args.notice_progress = notice_progress
    progress(0, 'preparing sequential source scans')
    module = load_pipeline()
    # Cap all connections, including the embedded France label loader.
    connect = duckdb.connect
    with tempfile.TemporaryDirectory(prefix='france-patterns-', dir=args.temp) as tmp:
        work = Path(tmp)
        def limited_connect(*a, **kw):
            c = connect(*a, **kw)
            c.execute("SET memory_limit='768MB'")
            c.execute('SET threads=2')
            c.execute('SET temp_directory=?', [str(work/'spill')])
            return c
        module.duckdb.connect = limited_connect
        try:
            with limited_connect() as con:
                inputs, meta = prepare(con, args, work)
            progress(1, 'loading labels and rating checks')
            adapted_rate(module)(inputs, args.links, args.finality, 'irregular-award', work/'rated')
            progress(2, 'writing aggregate output')
        except Exception as error:
            progress(1, 'failed', type(error).__name__)
            raise
        finally:
            module.duckdb.connect = connect
        data = json.loads((work/'rated/rate-irregular-award.json').read_text())
    data['sections']['main'] = [r for r in data['sections']['main'] if r['check'] in NUMERIC or r['check'] in BINARY]
    data['metadata'] = dict(meta, sample_buyers=args.sample, smoke_test=bool(args.sample),
        elapsed_seconds=round(time.monotonic()-started,2),
        peak_rss_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1),
        notes=['Administrative irregular-award labels, not collusion/criminal findings.',
               'Partial/proxy definitions and missing fields: france-pattern-checks-plan.md.',
               'Buyer aggregates are attached to contracts and use the unchanged France buyer-weighted rating.',
               'Historical checks use downloaded history; left truncation and publication delays apply.'])
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    lines = ['# France investigator checks', '',
             'SMOKE TEST ONLY' if args.sample else 'Full linked-buyer cohort', '',
             'Label family: administrative irregular award. Intervals: existing France 95% shrunk-LR bootstrap.', '',
             '```json',json.dumps(data['metadata'],indent=2),'```','']
    for section, results in data['sections'].items():
        lines += [f'## {section}', '',
            '| Check | Range [lo, hi) / accepted | Label share | Comparison share | Raw LR | Shrunk LR | 95% LR interval / skip |',
            '|---|---|---:|---:|---:|---:|---|']
        for r in results:
            if 'skip' in r:
                lines.append(f"| {r['check']} | | | | | | {r['skip']} |")
            else:
                lines.append(f"| {r['check']} | {r.get('range','')} / {r.get('range_accepted','')} | "
                    f"{r['combined']['rate']} | {r['comparison']['rate']} | {r['lr_raw']} | "
                    f"{r['lr_shrunk']} | {r.get('lr_ci')} |")
        lines.append('')
    output='\n'.join(lines)+'\n'
    (args.out/'results.md').write_text(output)
    progress(3, 'complete')
    print(output)


if __name__=='__main__':
    main()
