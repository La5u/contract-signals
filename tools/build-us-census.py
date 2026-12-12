#!/usr/bin/env python3
"""Build the unscored Census case from import-us-fpds.py's annual databases."""
import argparse
import json
import sqlite3
from pathlib import Path

# Public award identifiers only, transcribed from the Census request.
PIIDS = """
1333LC21C00000018 1333LC22C00000011 1333LC22C00000014
1333LC22C00000015 1333LC22C00000018 1333LC22C00000027
1333LC22C00000029 1333LC22C00000030 1333LC22C00000031
1333LC22C00000033 1333LC22C00000034 1333LC23C00000012
1333LC23C00000017 1333LC23C00000026 1333LC23C00000030
1333LC23C00000031 1333LC23C00000032 1333LC23C00000034
1333LC23C00000035 1333LC23C00000040 1333LC23C00000041
1333LC23P00000081 1333LC24C00000004 1333LC24C00000006
1333LC24C00000015 1333LC24C00000016 1333LC24C00000020
1333LC24C00000024 1333LC24C00000025 1333LC24C00000026
1333LC24C00000027 1333LC24C00000029 1333LC24C00000036
1333LC24P00000079 1333LC24P00000081 13ADEP25C00000018
13ADEP25C00000026 13ADEP25C00000027 13ADEP25C00000029
13ADEP25C00000031 13ADEP25C00000034 13ADEP25P00000013
""".split()


def read_award(db, piid):
    key = f"CONT_AWD_{piid}_1323_-NONE-_-NONE-"
    rows = db.execute("""
        SELECT action_date, awarding_office_code, recipient_name,
               potential_total_value_of_award, extent_competed_code, type_of_set_aside_code
        FROM tx WHERE contract_award_unique_key = ? AND modification_number = '0'
    """, (key,)).fetchall()
    if len(rows) != 1:
        raise ValueError(f"{piid}: expected one original action, got {len(rows)}")
    date, office, vendor, value, extent, aside = rows[0]
    if (office, extent, aside) != (piid[:6], "B", "8AN") or not vendor or value is None:
        raise ValueError(f"{piid}: review original action before publication")
    return dict(piid=piid, date=date, office=office, vendor=vendor, value=value,
                source=f"https://www.usaspending.gov/award/{key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path.home()/".cache/contract-signals/us-fpds/db")
    args = parser.parse_args()
    if len(PIIDS) != 42 or len(set(PIIDS)) != 42:
        raise ValueError("Expected 42 distinct requested awards")
    awards = []
    for year in range(2021, 2026):
        path = args.db / f"fy{year}.sqlite"
        db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            awards.extend(read_award(db, p) for p in PIIDS if p[6:8] == str(year)[2:])
        finally:
            db.close()
    if len(awards) != len(PIIDS):
        raise ValueError("Unexpected fiscal year")
    awards.sort(key=lambda row: (row["date"], row["piid"]))
    coverage = dict(selection="Awards listed in the Census records request of 2026-11-29",
                    fiscalYears=[2021, 2022, 2023, 2024, 2025], requested=len(PIIDS),
                    matched=len(awards), offices=sorted({a["office"] for a in awards}),
                    recipients=len({a["vendor"] for a in awards}), currency="USD",
                    valueField="potential_total_value_of_award", modification="0", scored=False)
    out = Path(__file__).resolve().parents[1] / "data/us-census"
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [("awards", awards), ("coverage", coverage)]:
        (out / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
