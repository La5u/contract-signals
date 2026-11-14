#!/usr/bin/env python3
"""France rejections to read (france-labels-plan.md, note 2026-10-30): award-related rejections by keyword; all
with a no-harm / assumed-irregularity phrase, plus a random sample of 500 of the others (seed 1).
Run from the repository root; writes extract/rejections-noharm.txt and extract/rejections-sample.txt."""
import importlib.util, random, re
spec = importlib.util.spec_from_file_location('fr', 'tools/extract-france-admin-rulings.py')
fr = importlib.util.module_from_spec(spec); spec.loader.exec_module(fr)
AWARD = re.compile(r"L\.?\s*551-1|L\.?\s*551-13|référé précontractuel|référé contractuel|contestation de (la )?validité|"
                   r"Tarn-et-Garonne|obligations de publicité et de mise en concurrence|offre (anormalement basse|irrégulière|"
                   r"inacceptable)|critères? d'attribution|rejet (de son|de l'|de leur) offre|attribution du (marché|contrat)", re.I)
NOHARM = re.compile(r"(n'|ne l')(a|ont|est|sont) pas (été )?(susceptibles? de l'avoir |de nature à l'avoir )?lésée?s?|"
                    r"sans incidence sur|n'a pas eu d'influence|à le supposer établi", re.I)
noharm, other = [], []
for rid in sorted(fr.paths()):
    if fr.solution_group(fr.parse(rid)[0]['Solution']) != 'rejections':
        continue
    text = fr.ruling_text(rid)[1]
    if AWARD.search(text):
        (noharm if NOHARM.search(text) else other).append(rid)
sample = sorted(random.Random(1).sample(other, 500))
for name, ids in (('rejections-noharm.txt', noharm), ('rejections-sample.txt', sample)):
    (fr.BASE / 'extract' / name).write_text('\n'.join(ids) + '\n')
print(f'{len(noharm)} no-harm, {len(other)} other award-related, sample {len(sample)}')
