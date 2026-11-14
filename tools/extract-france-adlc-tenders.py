#!/usr/bin/env python3
"""Rigged public tenders named in Autorité de la concurrence decisions (French collusion labels; research item 2026-11-14).

Input: the authority's open full-text export (data.gouv.fr "Décisions publiées par l'Autorité de la concurrence depuis
1988", adlc-texte-complet-publications.json) in ~/.cache/contract-signals/france-adlc/. Contentious decisions (-D-) that
discuss public tenders at length (>= --min-mentions mentions of marché(s) public(s) / appel(s) d'offres) and were taken in
or after --since are read by a public-text model through ~/.local/bin/mistral (default DeepSeek), which lists every
individual tender the decision finds rigged. Output (local cache only, never the repository; it holds firm names):
~/.cache/contract-signals/france-adlc/tenders/<decision>.json, one per decision, resumable.

  python3 tools/extract-france-adlc-tenders.py [--since 2017] [--min-mentions 10] [--model M] [--workers 4] [--only ID ...]
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIR = Path.home() / '.cache/contract-signals/france-adlc'
MISTRAL = Path.home() / '.local/bin/mistral'
MENTION = re.compile(r"march[ée]s? publics?|appels? d.offres", re.I)
MAX_CHARS = 900_000   # DeepSeek has 1M tokens; French runs ~3.5 chars/token, so this is far inside

SYSTEM = """You read a decision of the French competition authority (Autorité de la concurrence). List every individual
public tender (marché public, appel d'offres, lot, consultation) that the decision finds was affected by the sanctioned
anticompetitive practice (bid rigging, cover bids, market sharing, exchange of information before bidding). Only tenders
the decision itself identifies individually (a buyer plus an object, lot, reference or date). Do not list tenders that are
only mentioned as context, or practices the decision rejects or does not sanction. Answer with JSON only:
{"decision_outcome": "sanction" | "no sanction" | "commitments" | "other",
 "sanctioned_practice": "<short French or English summary>",
 "tenders": [{"buyer": "<contracting authority as named>", "buyer_siren": "<9 digits if the text gives it, else null>",
   "object": "<object of the contract>", "lot": "<lot number/name or null>", "reference": "<tender/notice reference or null>",
   "launch_date": "<YYYY-MM-DD or YYYY-MM or YYYY of the call for tenders, or null>",
   "award_date": "<YYYY-MM-DD or YYYY-MM or YYYY of the award, or null>",
   "winner": "<awarded firm as named, or null>", "winner_siren": "<9 digits or null>",
   "amount_eur": <number or null>, "participants_in_practice": ["<firm>", ...],
   "finding": "<one sentence: what the decision found for this tender>", "quote": "<<= 30 words from the text>"}]}"""


def decisions(since, min_mentions, only):
    rows = json.load(open(DIR / 'adlc-texte-complet-publications.json', encoding='utf-8'))
    out = []
    for r in rows:
        i = str(r.get('id_decision') or '')
        if '-D-' not in i:
            continue
        year = int(i[:2]) + (2000 if int(i[:2]) < 50 else 1900)
        text = str(r.get('texte_complet_decision') or '')
        if only:
            if i in only:
                out.append((i, year, text))
        elif year >= since and len(MENTION.findall(text)) >= min_mentions:
            out.append((i, year, text))
    return out


def extract(item, model):
    i, year, text = item
    path = DIR / 'tenders' / f'{i}.json'
    if path.exists():
        return i, 'cached', None
    prompt = f'Decision {i} ({year}). Full text follows.\n\n' + text[:MAX_CHARS]
    for attempt in range(3):
        p = subprocess.run([str(MISTRAL), '-m', model, '--json', '-s', SYSTEM, '--max-tokens', '16000', '-t', '900'],
                           input=prompt, capture_output=True, text=True)
        if p.returncode == 0:
            try:
                got = json.loads(p.stdout)
                break
            except json.JSONDecodeError:
                pass
        err = (p.stderr or '')[-300:]
    else:
        return i, 'failed', err
    got.update(decision=i, decision_year=year, model=model, truncated=len(text) > MAX_CHARS)
    tmp = path.with_suffix('.part')
    tmp.write_text(json.dumps(got, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    tmp.rename(path)
    return i, f"{len(got.get('tenders') or [])} tenders, {got.get('decision_outcome')}", None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--since', type=int, default=2017)
    p.add_argument('--min-mentions', type=int, default=10)
    p.add_argument('--model', default='deepseek-v4-1-flash-1017')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--only', nargs='*')
    a = p.parse_args()
    (DIR / 'tenders').mkdir(parents=True, exist_ok=True)
    items = decisions(a.since, a.min_mentions, set(a.only or ()))
    print(f'{len(items)} decisions', flush=True)
    failed = 0
    with ThreadPoolExecutor(a.workers) as pool:
        for n, (i, status, err) in enumerate(pool.map(lambda x: extract(x, a.model), items), 1):
            print(f'{n}/{len(items)} {i}: {status}' + (f' ({err})' if err else ''), flush=True)
            failed += status == 'failed'
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
