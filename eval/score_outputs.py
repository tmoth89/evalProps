#!/usr/bin/env python3
"""Score JSONL model outputs against the separate transparent rubric."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUBRIC = ROOT / "eval" / "rubric.jsonl"


def numbers(text):
    found = []
    for token in re.findall(r"(?<![A-Za-z])[-+]?\$?\d[\d,]*(?:\.\d+)?%?", text):
        cleaned = token.replace("$", "").replace(",", "").replace("%", "")
        try:
            found.append(float(cleaned))
        except ValueError:
            pass
    return found


def criterion_score(text, criterion):
    lower = text.lower()
    kind = criterion["type"]
    if kind == "number":
        return float(any(abs(n - criterion["target"]) <= criterion["tolerance"] for n in numbers(text)))
    if kind == "numbers_all":
        remaining = numbers(text)
        matched = 0
        tolerances = criterion.get("tolerances", [criterion.get("tolerance", 0)] * len(criterion["targets"]))
        for target, tolerance in zip(criterion["targets"], tolerances):
            idx = next((i for i, n in enumerate(remaining) if abs(n - target) <= tolerance), None)
            if idx is not None:
                matched += 1
                remaining.pop(idx)
        return matched / len(criterion["targets"])
    if kind == "all_terms":
        return float(all(term.lower() in lower for term in criterion["terms"]))
    if kind == "any_terms":
        return float(any(term.lower() in lower for term in criterion["terms"]))
    if kind == "concept_groups":
        hits = sum(any(term.lower() in lower for term in group) for group in criterion["groups"])
        return min(1.0, hits / criterion["minimum_groups"])
    raise ValueError(f"unknown criterion type: {kind}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 eval/score_outputs.py eval/outputs.jsonl")
    task_rows = [json.loads(line) for line in RUBRIC.read_text(encoding="utf-8").splitlines() if line.strip()]
    output_rows = [json.loads(line) for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if line.strip()]
    outputs = {row["task_id"]: row["output"] for row in output_rows}
    total = 0.0
    max_total = 0.0
    for task in task_rows:
        text = outputs.get(task["task_id"], "")
        if not isinstance(text, str):
            text = json.dumps(text, ensure_ascii=False)
        earned = sum(c["weight"] * criterion_score(text, c) for c in task["criteria"])
        total += earned
        max_total += sum(c["weight"] for c in task["criteria"])
        print(f"{task['task_id']}: {earned:.3f}")
    print(f"overall: {100 * total / max_total:.1f}/100")


if __name__ == "__main__":
    main()
