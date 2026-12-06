#!/usr/bin/env python3
"""Export HUD's public LIHTC project workbook to CSV using Python's standard library."""
import argparse
import csv
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def column_index(cell_ref):
    letters = re.match(r"[A-Z]+", cell_ref).group(0)
    n = 0
    for letter in letters:
        n = n * 26 + ord(letter) - 64
    return n - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/processed/hud_lihtc/LIHTCPUB.xlsx")
    parser.add_argument("--output", default="data/processed/hud_lihtc/lihtcpub.csv")
    args = parser.parse_args()
    source, output = ROOT / args.input, ROOT / args.output
    if not source.exists():
        parser.error(f"missing {source}; run scripts/collect_reference_data.py --latest")

    with zipfile.ZipFile(source) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            for item in ET.fromstring(archive.read("xl/sharedStrings.xml")).findall("m:si", NS):
                strings.append("".join(t.text or "" for t in item.findall(".//m:t", NS)))
        sheet_path = "xl/worksheets/sheet1.xml"
        output.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(sheet_path) as sheet, output.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            for _, row in ET.iterparse(sheet, events=("end",)):
                if row.tag != f"{{{NS['m']}}}row":
                    continue
                values = {}
                for cell in row.findall("m:c", NS):
                    idx = column_index(cell.attrib["r"])
                    kind = cell.attrib.get("t")
                    if kind == "inlineStr":
                        val = "".join(t.text or "" for t in cell.findall(".//m:t", NS))
                    else:
                        node = cell.find("m:v", NS)
                        val = node.text if node is not None else ""
                        if kind == "s" and val:
                            val = strings[int(val)]
                    values[idx] = val
                if values:
                    width = max(values) + 1
                    writer.writerow([values.get(i, "") for i in range(width)])
                row.clear()
    print(f"wrote {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
