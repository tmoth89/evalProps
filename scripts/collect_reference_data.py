#!/usr/bin/env python3
"""Download official Census BPS annual state/county files and record provenance."""
import argparse
import csv
import hashlib
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www2.census.gov/econ/bps"
MANIFEST = ROOT / "data" / "manifest.csv"
FIELDS = ["source_id", "year", "geography", "filename", "source_url", "retrieved_at", "bytes", "sha256"]


def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; evalProps-reference-data/1.0)",
        "Accept": "*/*",
        "Referer": "https://www.nyserda.ny.gov/",
    })
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--latest", action="store_true", help="collect the latest final annual release (2025 as of 2026-11-07)")
    group.add_argument("--years", help="inclusive year range, e.g. 2020-2025")
    parser.add_argument("--force", action="store_true", help="replace existing raw files")
    args = parser.parse_args()
    if args.latest:
        years = [2025]
    else:
        try:
            first, last = (int(x) for x in args.years.split("-", 1))
            if first < 1991 or last > 2025 or first > last:
                raise ValueError
            years = list(range(first, last + 1))
        except ValueError:
            parser.error("--years must be a range from 1991 through 2025, e.g. 2020-2025")

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    if MANIFEST.exists():
        with MANIFEST.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    existing = {(r["source_id"], r["year"], r["geography"]) for r in rows}
    for year in years:
        for geography, folder, prefix in (("state", "State", "st"), ("county", "County", "co")):
            filename = f"{prefix}{year}a.txt"
            url = f"{BASE}/{folder}/{filename}"
            target = ROOT / "data" / "raw" / "census_bps" / str(year) / filename
            if target.exists() and not args.force:
                print(f"skip existing {target.relative_to(ROOT)}")
                key = ("CENSUS_BPS", str(year), geography)
                if key not in existing:
                    payload = target.read_bytes()
                    rows.append({"source_id": "CENSUS_BPS", "year": year, "geography": geography,
                        "filename": str(target.relative_to(ROOT)), "source_url": url,
                        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
                    existing.add(key)
                continue
            try:
                payload = get(url)
            except (urllib.error.URLError, TimeoutError) as exc:
                print(f"ERROR {url}: {exc}", file=sys.stderr)
                return 1
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            record = {
                "source_id": "CENSUS_BPS", "year": year, "geography": geography,
                "filename": str(target.relative_to(ROOT)), "source_url": url,
                "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            }
            key = (record["source_id"], str(year), geography)
            if key in existing:
                rows = [r for r in rows if (r["source_id"], r["year"], r["geography"]) != key]
            rows.append(record)
            existing.add(key)
            print(f"saved {target.relative_to(ROOT)} ({len(payload):,} bytes)")
        extras = [
            ("CENSUS_MF_CPI", "quarterly", "https://www.census.gov/construction/c30/xlsx/mf_qtrly.xlsx", "data/raw/census_mf_cpi/mf_qtrly.xlsx"),
            ("NYSERDA_BOE", "June-2024", "https://www.nyserda.ny.gov/-/media/Project/Nyserda/Files/Programs/BOE/BOE-Cost-Data-26-BOE-Round-1-2-3-and-4.xlsx", "data/raw/nyserda_boe/construction_cost_data_2024.xlsx"),
            ("HUD_LIHTC", "1987-2024", "https://www.huduser.gov/lihtc/lihtcpub.zip", "data/raw/hud_lihtc/lihtcpub.zip"),
        ]
        for source_id, period, url, relative in extras:
            target = ROOT / relative
            key = (source_id, period, "US")
            if target.exists() and not args.force:
                print(f"skip existing {target.relative_to(ROOT)}")
                if key not in existing:
                    payload = target.read_bytes()
                    rows.append({"source_id": source_id, "year": period, "geography": "US",
                        "filename": relative, "source_url": url,
                        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
                    existing.add(key)
                continue
            try:
                payload = get(url)
            except (urllib.error.URLError, TimeoutError) as exc:
                print(f"WARNING source unavailable, continuing: {url}: {exc}", file=sys.stderr)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            rows = [r for r in rows if (r["source_id"], r["year"], r["geography"]) != key]
            rows.append({"source_id": source_id, "year": period, "geography": "US",
                "filename": relative, "source_url": url,
                "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
            existing.add(key)
            print(f"saved {target.relative_to(ROOT)} ({len(payload):,} bytes)")
    # BEA's public flat-file archives hold historical state and metro RPP data.
    # Collect them on --latest as the companion regional context dataset.
    if args.latest:
        for archive in ("SARPP", "MARPP"):
            url = f"https://apps.bea.gov/regional/zip/{archive}.zip"
            target = ROOT / "data" / "raw" / "bea_rpp" / f"{archive}.zip"
            if target.exists() and not args.force:
                print(f"skip existing {target.relative_to(ROOT)}")
                key = ("BEA_RPP", "2008-2024", archive.lower())
                if key not in existing:
                    payload = target.read_bytes()
                    rows.append({"source_id": "BEA_RPP", "year": "2008-2024", "geography": archive.lower(),
                        "filename": str(target.relative_to(ROOT)), "source_url": url,
                        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
                    existing.add(key)
                continue
            try:
                payload = get(url)
            except (urllib.error.URLError, TimeoutError) as exc:
                print(f"ERROR {url}: {exc}", file=sys.stderr)
                return 1
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
            record = {
                "source_id": "BEA_RPP", "year": "2008-2024", "geography": archive.lower(),
                "filename": str(target.relative_to(ROOT)), "source_url": url,
                "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            }
            key = (record["source_id"], record["year"], record["geography"])
            if key in existing:
                rows = [r for r in rows if (r["source_id"], r["year"], r["geography"]) != key]
            rows.append(record)
            existing.add(key)
            print(f"saved {target.relative_to(ROOT)} ({len(payload):,} bytes)")
    rows.sort(key=lambda r: (r["year"], r["geography"]))
    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
