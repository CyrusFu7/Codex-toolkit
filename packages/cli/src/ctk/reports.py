"""Stable JSON summaries. Raw file excerpts and local paths stay out."""

from __future__ import annotations

import json
from collections import Counter

from . import doctor, skills


def emit(command: str, code: int, items: list, **extra) -> int:
    report = dict(schema_version=1, command=command, exit_code=code,
                  items=items, **extra)
    print(json.dumps(report, sort_keys=True))
    return code


def environment(checks: list[doctor.Check], code: int) -> int:
    items = [{"name": c.name, "level": c.level.value} for c in checks]
    counts = Counter(c.level.value for c in checks)
    summary = {level.value: counts[level.value] for level in doctor.CheckLevel}
    return emit("doctor", code, items, summary=summary)


def validation(results: list[skills.SkillResult], code: int) -> int:
    items = []
    for result in results:
        counts = Counter(i.level for i in result.issues)
        items.append(dict(name=result.name, ok=result.ok,
                          errors=counts["error"], warnings=counts["warning"]))
    summary = dict(total=len(results), passed=sum(r.ok for r in results))
    return emit("skills validate", code, items, summary=summary)
