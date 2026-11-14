"""Split script.js into ordered classic scripts by line ranges (1-based, inclusive). No line is edited."""
import sys
from pathlib import Path
root = Path(sys.argv[1])
src = (root / 'script.js').read_text(encoding='utf-8').split('\n')
assert src[0] == "'use strict';"
n = len(src)
PLAN = {
 'scoring.js': ("// Vigilance index framework shared by every country (docs/score-v3.md): cohorts, check kinds, points\n"
                "// basis, the universal late-publication check, and getAssessment, which hands each record to its\n"
                "// country's check set (checks-*.js). Engine files: no DOM; tools/engine.cjs lists their order.",
                [(2, 20), (55, 87), (256, 260), (279, 415), (471, 614), (976, 1078)]),
 'checks-france.js': ("// France (DECP, BOAMP, notices): bidding period, software-maintenance context, legal direct-award\n"
                      "// thresholds and the French check set (docs/score-v3.md).",
                      [(21, 54), (261, 278), (416, 470), (621, 686)]),
 'checks-colombia.js': ("// Colombia (SECOP II) check set (docs/score-colombia.md).", [(88, 182), (687, 770)]),
 'checks-paraguay.js': ("// Paraguay (DNCP) check set (docs/score-paraguay.md).", [(183, 255), (771, 848)]),
 'checks-national.js': ("// Ukraine (Prozorro), TED eForms (Portugal, Romania, Czechia), Chile and the UK: one check set with\n"
                        "// per-family labels and scope (docs/score-ukraine.md, docs/score-ted.md); South Korea is not assessed.",
                        [(615, 620), (849, 975)]),
 'records.js': ("// Records: preparation of a loaded cohort (cohort-wide context), validation, grouping, search and\n"
                "// selection. Engine file: no DOM.", [(1079, 1592)]),
 'views.js': ("// Views of records: page summaries, URL view state, South Korea's static files, profiles, exports, and\n"
              "// the DOM helpers for links and evidence shared by the explorer.", [(1593, 2142)]),
 'script.js': ("// The explorer page (index.html): loading, filters, table, record panel, review notes and exports.\n"
               "// Scoring and records come from the engine files loaded before it (tools/engine.cjs).", [(2143, n)]),
}
used = sorted(r for _, rs in PLAN.values() for r in rs)
covered = [i for a, b in used for i in range(a, b + 1)]
assert covered == list(range(2, n + 1)), 'ranges must cover lines 2..end exactly once'
out = {}
for name, (header, ranges) in PLAN.items():
    parts = []
    for a, b in ranges:
        block = src[a - 1:b]
        while block and block[0].strip() == '': block = block[1:]
        while block and block[-1].strip() == '': block = block[:-1]
        parts.append('\n'.join(block))
    out[name] = header + "\n'use strict';\n\n" + '\n\n'.join(parts) + '\n'
for name, text in out.items():
    (root / name).write_text(text, encoding='utf-8')
    print(f'{name}: {text.count(chr(10))} lines')
