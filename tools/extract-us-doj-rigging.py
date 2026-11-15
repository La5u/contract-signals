#!/usr/bin/env python3
"""US collusion label candidates from DOJ press releases (research/calibration/us-labels-plan.md, step 1).

Input: the release archive of tools/fetch-us-doj-press.py (~/.cache/contract-signals/us-doj/press/*.json.gz). Releases
that mention bid rigging / cover bids / collusion together with public-procurement words are read by a public-text
model through ~/.local/bin/mistral (default DeepSeek), which returns the scheme: companies, agencies, contract or
solicitation numbers, products, conduct years, federal or state/local funding, outcome. Individuals' names are not
asked for. Output (local cache only, it holds company names): ~/.cache/contract-signals/us-labels/doj-rigging/<uuid>.json,
one per release, resumable; progress line per release on stdout.

  python3 tools/extract-us-doj-rigging.py [--model M] [--workers 4] [--limit N]
"""
import argparse
import gzip
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CACHE = Path.home() / '.cache/contract-signals'
PRESS = CACHE / 'us-doj/press'
OUT = CACHE / 'us-labels/doj-rigging'
MISTRAL = Path.home() / '.local/bin/mistral'
RIGGING = re.compile(r'bid[- ]rigg|rigged bids|cover bids?|collu', re.I)
PUBLIC = re.compile(r'federal contract|government contract|Department of Defense|Army|Navy|Air Force|GSA|Veterans '
                    r'Affairs|USAID|federally funded|procurement|public contract|school district|state contract|'
                    r'municipal', re.I)
TAGS = re.compile(r'<[^>]+>')

SYSTEM = """You read a U.S. Department of Justice press release. Decide whether it reports a bid-rigging, cover-bid,
price-fixing or market-allocation scheme that affected PUBLIC procurement (federal, state, local or federally funded
contracts), and extract it. Do not output names of individual people; companies only. Answer with JSON only:
{"relevant": true | false,
 "conduct": ["bid_rigging" | "cover_bids" | "price_fixing" | "market_allocation" | "bribery" | "other"],
 "funding": "federal" | "federally_funded_state_local" | "state_local" | "unknown",
 "outcome": "plea" | "conviction" | "indictment" | "settlement" | "sentencing" | "other",
 "outcome_date": "<YYYY-MM-DD or null>",
 "companies": ["<company as named>", ...],
 "agencies": ["<buying agency/office as named, e.g. Army Corps of Engineers, Fort Bragg>", ...],
 "contract_numbers": ["<contract, task order or solicitation number exactly as written>", ...],
 "products": "<what was bought, short>",
 "places": ["<city/state/country of the contracts>", ...],
 "conduct_years": "<YYYY-YYYY or YYYY or null>",
 "affected_amount_usd": <number or null>,
 "quote": "<= 30 words from the release describing the scheme"}"""


def releases():
    for path in sorted(PRESS.glob('*.json.gz')):
        data = json.load(gzip.open(path))
        for r in data if isinstance(data, list) else data.get('results', []):
            body = r.get('body')
            body = body.get('value', '') if isinstance(body, dict) else str(body or '')
            text = ' '.join(TAGS.sub(' ', body).split())
            if RIGGING.search(r.get('title', '') + ' ' + text) and PUBLIC.search(r.get('title', '') + ' ' + text):
                yield {'uuid': r.get('uuid'), 'title': r.get('title'), 'date': r.get('date'), 'url': r.get('url'),
                       'text': text}


def extract(r, model):
    path = OUT / f"{r['uuid']}.json"
    if path.exists():
        return r['uuid'], 'cached', None
    prompt = f"Title: {r['title']}\nURL: {r['url']}\n\n{r['text'][:60000]}"
    err = ''
    for _ in range(3):
        p = subprocess.run([str(MISTRAL), '-m', model, '--json', '-s', SYSTEM, '--max-tokens', '4000', '-t', '300'],
                           input=prompt, capture_output=True, text=True)
        if p.returncode == 0:
            try:
                got = json.loads(p.stdout)
                break
            except json.JSONDecodeError:
                err = 'invalid JSON'
                continue
        err = (p.stderr or '')[-300:]
    else:
        return r['uuid'], 'failed', err
    got.update(uuid=r['uuid'], title=r['title'], release_date=r['date'], url=r['url'], model=model)
    tmp = path.with_suffix('.part')
    tmp.write_text(json.dumps(got, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    tmp.rename(path)
    return r['uuid'], f"relevant={got.get('relevant')} funding={got.get('funding')}", None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--model', default='deepseek-v4-1-flash-1017')
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--limit', type=int)
    a = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    items = list(releases())[:a.limit]
    print(f'{len(items)} releases', flush=True)
    failed = 0
    with ThreadPoolExecutor(a.workers) as pool:
        for n, (uuid, status, err) in enumerate(pool.map(lambda r: extract(r, a.model), items), 1):
            print(f'{n}/{len(items)} {uuid}: {status}' + (f' ({err})' if err else ''), flush=True)
            failed += status == 'failed'
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
