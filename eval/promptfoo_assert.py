#!/usr/bin/env python3
"""Promptfoo assertion backed by the transparent weighted checklist rubric."""
import json
from pathlib import Path

from score_outputs import criterion_score

RUBRIC_PATH = Path(__file__).resolve().with_name("rubric.jsonl")
RUBRICS = {
    row["task_id"]: row
    for row in (json.loads(line) for line in RUBRIC_PATH.read_text(encoding="utf-8").splitlines() if line.strip())
}


def get_assert(output, context):
    task_id = context.get("vars", {}).get("task_id")
    rubric = RUBRICS.get(task_id)
    if rubric is None:
        return {"pass": False, "score": 0, "reason": f"No rubric for task_id={task_id!r}"}
    components = []
    earned = 0.0
    possible = 0.0
    for criterion in rubric["criteria"]:
        score = criterion_score(output, criterion)
        weight = criterion["weight"]
        earned += score * weight
        possible += weight
        components.append({
            "pass": score >= 0.999,
            "score": score,
            "reason": f"{criterion['type']} checklist: {score:.2f}; weight {weight:.2f}",
        })
    score = earned / possible if possible else 0.0
    return {
        "pass": score >= 0.8,
        "score": score,
        "reason": f"Weighted checklist score for {task_id}: {score:.3f}",
        "componentResults": components,
    }
