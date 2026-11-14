#!/usr/bin/env python3
"""Research only: keep the public-procurement rulings of the French administrative courts' open data.

Source: opendata.justice-administrative.fr (Conseil d'État, Licence Ouverte 2.0), one zip of XML rulings per court level
and month: DTA (tribunaux administratifs, from 2022-06), DCA (cours administratives d'appel, from 2022-03),
DCE (Conseil d'État, from 2021-06). Each zip (~66 MB for the tribunals) is read in memory through polite_http and
rulings matching PROC are written to ~/.cache/contract-signals/france-admin/rulings/<level>/<file>.xml, and since
2026-11-04 every zip is kept whole in france-admin/zips/<level>/ (owner: raw downloads keep everything, for future
indicators). Resumable: months in done.txt whose zip is saved are skipped (the current month is always refetched,
it grows twice a month); stops while less than 10 GB would stay free.
"""
import argparse
import io
import re
import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polite_http  # noqa: E402

SITE = 'https://opendata.justice-administrative.fr'
BASE = polite_http.CACHE / 'france-admin'
FREE_MIN = 10 * 1024 ** 3
LEVELS = {'DTA': 'TA', 'DCA': 'CAA', 'DCE': 'CE'}
# A ruling on a public contract cites the procurement code, the pre-contractual or contractual summary procedure,
# the Tarn-et-Garonne action by third parties, or an ousted bidder. Loose on purpose: the reader decides relevance.
PROC = re.compile(r'code de la commande publique|code des march[ée]s publics|r[ée]f[ée]r[ée] (pr[ée])?contractuel'
                  r'|L\. ?551-(1|13)\b|Tarn-et-Garonne|candidat (irr[ée]guli[èe]rement )?[ée]vinc[ée]'
                  r'|march[ée]s? publics?|contrat de concession|d[ée]l[ée]gation de service public', re.I)


def months(level, client):
    page = client.get(f'{SITE}/{level}/').body.decode('utf-8', 'replace')
    return sorted(set(re.findall(rf'href="(/{level}/\d{{4}}/\d{{2}}/[A-Z]+_\d{{6}}\.zip)"', page)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--levels', nargs='*', default=list(LEVELS))
    parser.add_argument('--out', type=Path, default=BASE)
    args = parser.parse_args()
    client = polite_http.PoliteClient(log_path=args.out / 'requests.jsonl', max_bytes=400 * 1024 * 1024, timeout=600)
    done_file = args.out / 'done.txt'
    done = set(done_file.read_text().split()) if done_file.exists() else set()
    current = date.today().strftime('%Y%m')
    for level in args.levels:
        for path in months(level, client):
            zip_path = args.out / 'zips' / LEVELS[level] / Path(path).name
            if path in done and zip_path.exists():
                continue
            if shutil.disk_usage(args.out).free < FREE_MIN + 400 * 1024 * 1024:
                raise SystemExit(f'{path}: less than 10 GB would stay free; stopped')
            r = client.get(SITE + path)
            if r.status != 200:
                print(f'{path}: HTTP {r.status}', flush=True)
                continue
            zip_path.parent.mkdir(parents=True, exist_ok=True)
            part = zip_path.with_suffix('.part')
            part.write_bytes(r.body)
            part.replace(zip_path)
            z = zipfile.ZipFile(io.BytesIO(r.body))
            out = args.out / 'rulings' / LEVELS[level]
            out.mkdir(parents=True, exist_ok=True)
            kept = 0
            for name in z.namelist():
                if not name.endswith('.xml'):
                    continue
                data = z.read(name)
                if PROC.search(data.decode('utf-8', 'replace')):
                    (out / Path(name).name).write_bytes(data)
                    kept += 1
            print(f'{path}: {len(z.namelist())} rulings, {kept} kept', flush=True)
            if not path.endswith(f'_{current}.zip') and path not in done:
                with open(done_file, 'a') as f:
                    f.write(path + '\n')


if __name__ == '__main__':
    main()
