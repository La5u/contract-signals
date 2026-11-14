#!/usr/bin/env python3
"""Research reporting (owner 2026-11-13: "do it" to signed reporting): every Korean check with its sign, so that a
negative result shows as negative instead of "no points".

Per check: raw points (10 x log2 LR, unshrunk) with a 90 % interval (raw +- 1.645 SE), empirical-Bayes points with the
normal prior (no floor), the old rule's points, labelled hits observed / expected, buyers, and a reason:
  positive        EB >= +1 point and the interval above 0
  negative        EB <= -1 point and the interval below 0
  too little data interval wider than 10 points (either way), not one of the above
  nothing         interval within 10 points and EB between -1 and +1, or the interval crosses 0
"few expected" marks checks expected on fewer than 5 labelled contracts (weighted): the labels hardly reach them.
The 1-point and 10-point lines sort the table for reading; they set no points.

  python3 -I tools/korea-signed-table.py --controls CONTROLS.json --eb EB-CONTROLS.json [--model NAME]   # controlled
  python3 -I tools/korea-signed-table.py --rows-eb EB-ROWS.json                                         # raw rows
"""
import argparse
import json


def reason(raw, se, eb):
    lo, hi = raw - 1.645 * se, raw + 1.645 * se
    if eb >= 1 and lo > 0:
        return 'positive'
    if eb <= -1 and hi < 0:
        return 'negative'
    if hi - lo > 10:
        return 'too little data'
    return 'nothing'


def table(rows):
    order = {'positive': 0, 'negative': 1, 'too little data': 2, 'nothing': 3}
    rows.sort(key=lambda r: (order[r['reason']], -abs(r['eb'])))
    out = ['| Check | Reason | EB points (no floor) | Raw points (90 % interval) | Old rule | Labelled hits obs. / exp. | Buyers |',
           '| --- | --- | --- | --- | --- | --- | --- |']
    for r in rows:
        few = ' (few expected)' if r.get('expected') is not None and r['expected'] < 5 else ''
        hits = f"{r['observed']:.1f} / {r['expected']:.1f}" if r.get('expected') is not None else '–'
        out.append(f"| {r['check']} | {r['reason']}{few} | {r['eb']:+.1f} | {r['raw']:+.1f} ({r['raw'] - 1.645 * r['se']:+.1f} to "
                   f"{r['raw'] + 1.645 * r['se']:+.1f}) | {r['today']:.1f} | {hits} | {r['buyers']} |")
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--controls')
    ap.add_argument('--eb')
    ap.add_argument('--model', default='value x type x period')
    ap.add_argument('--rows-eb')
    a = ap.parse_args()
    rows = []
    if a.controls:
        c = json.load(open(a.controls))['models'][a.model]
        e = json.load(open(a.eb))['models'][a.model]['checks']
        for k, x in e.items():
            raw, se = x['raw_points'], x['raw_se_points']
            rows.append({'check': k, 'raw': raw, 'se': se, 'eb': x['eb_normal_points'], 'today': x['today_points'],
                         'observed': c.get(k, {}).get('observed'), 'expected': c.get(k, {}).get('expected'),
                         'buyers': x.get('buyers'), 'reason': reason(raw, se, x['eb_normal_points'])})
    else:
        d = json.load(open(a.rows_eb))
        for k, x in d['full_fit'].items():
            raw, se, eb = x['raw'], x['raw_se_points'], x['eb-normal']
            rows.append({'check': k, 'raw': raw, 'se': se, 'eb': eb, 'today': x.get('today', 0.0),
                         'observed': None, 'expected': None, 'buyers': '–', 'reason': reason(raw, se, eb)})
    print(table(rows))


if __name__ == '__main__':
    main()
