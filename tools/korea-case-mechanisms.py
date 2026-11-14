#!/usr/bin/env python3
"""Research (owner 2026-11-12: "look at individual bad contracts, find how they were caught / what was done, and make
indicators based off that"). Reads every proven Korean case text and records HOW the scheme worked, HOW it was
caught and WHICH published fields would have shown it, so new checks come from what proven cases actually did.

Sources (all public texts, so Gemini on Vertex may read them; owner rule):
  kftc   Fair Trade Commission bid-rigging decisions: ~/.cache/contract-signals/korea/ftc/extract/<id>/decision.txt
  court  convicting court rulings the court reader marked relevant: korea/prec/extract/<serial>/{result.json,ruling.txt}
  bai    Board of Audit and Inspection reports: korea/bai/<id>/text.txt (when present)
Output: korea/mechanisms/<source>-<id>.json (resumable), then `--summary` tallies schemes, detection routes and the
published fields named, per source.

  python3 -I tools/korea-case-mechanisms.py --source kftc --limit 30          # pilot
  python3 -I tools/korea-case-mechanisms.py --source kftc court --workers 6
  python3 -I tools/korea-case-mechanisms.py --summary
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

K = Path.home() / '.cache/contract-signals/korea'
OUT = K / 'mechanisms'
MODEL = 'gemini-4-argon'
PROJECT = 'braided-potion-514523-h8'
TOKEN = Path.home() / '.config/vertex-token.sh'
LIMIT_CHARS = 150_000

SCHEMES = ['allocation-or-rotation', 'cover-bids', 'bid-suppression-or-withdrawal', 'consortium-to-avoid-competition',
           'bribe-for-award', 'leaked-estimate-or-reserve', 'tailored-specification', 'split-to-avoid-tender',
           'inflated-unit-price-or-quantity', 'fixed-percentage-markup', 'fake-quotes-for-private-contract',
           'short-delivery-or-fake-completion', 'false-inspection-or-acceptance', 'kickback-via-subcontract',
           'related-party-supplier', 'post-award-amendment-inflation', 'forged-qualification-documents',
           'failed-tender-then-private-contract', 'other']
DETECTION = ['leniency-application', 'whistleblower-or-complaint', 'kftc-data-screening', 'audit', 'prosecutor-or-police',
             'media', 'internal-inspection', 'other', 'unknown']

PROMPT = """You read one Korean public-procurement case (a Fair Trade Commission decision, a court ruling or a Board of
Audit report). Answer in English, as JSON only, with exactly these keys:

{
 "about_procurement": true/false (a public buyer's tender or contract is at the centre of the case),
 "schemes": [codes from this list that the text shows were actually done: %s],
 "scheme_detail": "two or three sentences: what was done, in concrete terms (who agreed what, how prices were set)",
 "how_detected": one code from: %s,
 "detection_detail": "one sentence; what first triggered the investigation, if the text says",
 "price_numbers": {"markup_pct": number or null (overpricing or fixed markup over a fair/reference price, in %%),
                    "agreed_bid_ratio_pct": number or null (bid rate to the estimate the winner was told to bid),
                    "cover_bid_rule": "how losers set their bids, e.g. 'x %% above the winner', or null"},
 "bid_pattern": {"preassigned_winner": true/false/null, "rotation_over_tenders": true/false/null,
                 "same_firms_repeatedly": true/false/null, "losers_did_not_really_compete": true/false/null},
 "official_involved": true/false/null,
 "visible_in_published_data": ["each published field or record that would have shown this scheme without inside
     information, e.g. 'bid amounts of all bidders', 'same bidders across tenders', 'unit prices in the contract',
     'contract amendments', 'notice history (failed tenders)', 'supplier registration date'; empty if none"],
 "not_visible_without": "what inside evidence was needed (e.g. 'meeting notes', 'bank transfers'), or null",
 "years": [years of the tenders or contracts],
 "quote": "one short Korean quote (under 200 characters) that shows the core of the scheme"
}

Use only the text. Mark a scheme only when the text says it happened, not when it is only alleged and rejected.

TEXT:
"""


_tok = {'v': None, 't': 0}
_lock = threading.Lock()


def token():
    with _lock:
        if not _tok['v'] or time.time() - _tok['t'] > 3000:
            _tok['v'] = subprocess.run([str(TOKEN)], capture_output=True, text=True, check=True).stdout.strip()
            _tok['t'] = time.time()
        return _tok['v']


def tally(usage, key):
    try:
        sys.path.append(str(Path.home() / '.config/waybar/ai-usage'))
        import tally as t
        t.record('gemini', MODEL, usage.get('promptTokenCount'),
                 (usage.get('candidatesTokenCount') or 0) + (usage.get('thoughtsTokenCount') or 0), key=key)
    except Exception:
        pass


def ask(text, key):
    body = json.dumps({'contents': [{'role': 'user', 'parts': [{'text': PROMPT % (', '.join(SCHEMES), ', '.join(DETECTION)) + text[:LIMIT_CHARS]}]}],
                       'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0,
                                            'thinkingConfig': {'thinkingLevel': 'low'}}}).encode()
    url = (f'https://aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/global/publishers/google/models/'
           f'{MODEL}:generateContent')
    err = ''
    for attempt in range(8):
        req = urllib.request.Request(url, body, {'Content-Type': 'application/json', 'Authorization': f'Bearer {token()}'})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                reply = json.load(r)
            tally(reply.get('usageMetadata') or {}, key)
            text = ''.join(p.get('text', '') for p in reply['candidates'][0]['content']['parts'] if not p.get('thought'))
            return json.loads(text), reply.get('usageMetadata')
        except urllib.error.HTTPError as e:
            err = f'HTTP {e.code}: {e.read()[:200].decode(errors="replace")}'
            if e.code == 401:
                _tok['v'] = None
            elif e.code not in (429, 500, 503):
                break
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as e:
            err = f'{type(e).__name__}: {e}'
        time.sleep(min(300, 15 * 2 ** attempt))
    raise RuntimeError(err)


def documents(sources):
    if 'kftc' in sources:
        for d in sorted((K / 'ftc/extract').iterdir()):
            f = d / 'decision.txt'
            if f.exists():
                yield 'kftc', d.name, f
    if 'court' in sources:
        for d in sorted((K / 'prec/extract').iterdir()):
            r, f = d / 'result.json', d / 'ruling.txt'
            try:
                if f.exists() and json.loads(r.read_text()).get('relevant'):
                    yield 'court', d.name, f
            except (OSError, json.JSONDecodeError):
                continue
    if 'bai' in sources:
        for d in sorted((K / 'bai').iterdir()):
            f = d / 'text.txt'
            if f.exists():
                yield 'bai', d.name, f


def one(src, doc_id, path):
    out = OUT / f'{src}-{doc_id}.json'
    if out.exists():
        return 'done'
    answer, usage = ask(path.read_text(errors='replace'), str(out))
    out.write_text(json.dumps({'source': src, 'id': doc_id, 'answer': answer, 'usage': usage}, ensure_ascii=False, indent=1))
    return 'ok'


def summary():
    rows = [json.loads(f.read_text()) for f in sorted(OUT.glob('*.json'))]
    for src in sorted({r['source'] for r in rows}):
        rs = [r['answer'] for r in rows if r['source'] == src and r['answer'].get('about_procurement')]
        print(f'\n## {src}: {len(rs)} procurement cases')
        print('schemes:', Counter(s for r in rs for s in set(r.get('schemes') or [])).most_common())
        print('detected by:', Counter(r.get('how_detected') for r in rs).most_common())
        print('fields that would have shown it:', Counter(v.lower() for r in rs for v in r.get('visible_in_published_data') or []).most_common(30))
        mk = [r['price_numbers'].get('markup_pct') for r in rs if (r.get('price_numbers') or {}).get('markup_pct')]
        br = [r['price_numbers'].get('agreed_bid_ratio_pct') for r in rs if (r.get('price_numbers') or {}).get('agreed_bid_ratio_pct')]
        print(f'markups stated: {len(mk)}, values {sorted(mk)[:40]}')
        print(f'agreed bid ratios stated: {len(br)}, values {sorted(br)[:40]}')
        rules = Counter((r.get('price_numbers') or {}).get('cover_bid_rule') for r in rs)
        rules.pop(None, None)
        print('cover-bid rules (first 30):', list(rules)[:30])
    tok = sum((r.get('usage') or {}).get('promptTokenCount', 0) for r in rows)
    print(f'\n{len(rows)} documents read, {tok / 1e6:.1f}M input tokens')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', nargs='+', default=['kftc', 'court'], choices=['kftc', 'court', 'bai'])
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--limit', type=int)
    ap.add_argument('--summary', action='store_true')
    a = ap.parse_args()
    if a.summary:
        return summary()
    OUT.mkdir(parents=True, exist_ok=True)
    docs = list(documents(a.source))[:a.limit]
    print(f'{len(docs)} documents', flush=True)
    done = Counter()
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one, *d): d for d in docs}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                done[f.result()] += 1
            except Exception as e:
                done['failed'] += 1
                print(f'{futs[f][0]}-{futs[f][1]}: {e}', flush=True)
            if i % 50 == 0 or i == len(docs):
                print(f'{i}/{len(docs)} {dict(done)}', flush=True)


if __name__ == '__main__':
    main()
