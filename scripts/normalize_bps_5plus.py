#!/usr/bin/env python3
"""Create a tidy 5+ unit Census BPS extract from downloaded annual state/county files."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FIELDS = ["survey_year", "geography_level", "state_fips", "county_fips", "geography_name",
                 "estimate_status", "buildings", "authorized_units", "permit_valuation_usd", "source_file"]


def value(row, index):
    raw = row[index].strip() if index < len(row) else ""
    return int(raw) if raw.lstrip("-").isdigit() else None


def parse_file(path, level, year):
    out = []
    with path.open(encoding="latin-1", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)  # grouped column headings
        next(reader, None)  # field labels
        next(reader, None)  # blank separator
        for row in reader:
            if not row or not row[0].strip().isdigit() or len(row) < 18:
                continue
            if level == "state":
                state_fips, county_fips, name = row[1].strip(), "", row[4].strip()
                estimate_start, reported_start = 14, 26
            else:
                state_fips, county_fips, name = row[1].strip(), row[2].strip(), row[5].strip()
                estimate_start, reported_start = 15, 27
            for status, start in (("all_estimates", estimate_start), ("reported_only", reported_start)):
                if len(row) < start + 3:
                    continue
                out.append({"survey_year": year, "geography_level": level, "state_fips": state_fips,
                    "county_fips": county_fips, "geography_name": name, "estimate_status": status,
                    "buildings": value(row, start), "authorized_units": value(row, start + 1),
                    # Census state files report valuation in thousands of dollars; county files use dollars.
                    "permit_valuation_usd": (value(row, start + 2) * 1000 if level == "state" and value(row, start + 2) is not None else value(row, start + 2)),
                    "source_file": str(path.relative_to(ROOT))})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2025)
    args = parser.parse_args()
    rows = []
    for level, folder, prefix in (("state", "State", "st"), ("county", "County", "co")):
        source = ROOT / "data" / "raw" / "census_bps" / str(args.year) / f"{prefix}{args.year}a.txt"
        if not source.exists():
            parser.error(f"missing {source}; run scripts/collect_reference_data.py --latest or --years {args.year}-{args.year}")
        rows.extend(parse_file(source, level, args.year))
    target = ROOT / "data" / "processed" / f"bps_5plus_{args.year}.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows):,} rows to {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
