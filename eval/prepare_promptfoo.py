#!/usr/bin/env python3
"""Convert model-safe eval/tasks.jsonl rows into Promptfoo's test-case shape."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = HERE / "tasks.jsonl"
target = HERE / "promptfoo_tests.jsonl"
rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
with target.open("w", encoding="utf-8") as f:
    for row in rows:
        test = {
            "vars": {
                "task_id": row["task_id"],
                "category": row["category"],
                "prompt": row["prompt"],
                "context": row["context"],
            }
        }
        f.write(json.dumps(test, ensure_ascii=False) + "\n")
print(f"Prepared {len(rows)} test cases in {target.name}")
