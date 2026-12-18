"""Offline pairing and structure checks for the repository's case format."""

from __future__ import annotations

import re
from pathlib import Path

from . import reports, skills


def case_errors(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return ["unreadable_case"]

    # This project uses exactly two H2 headings, outside code fences.
    headings = []
    fence = ""
    for index, line in enumerate(text.splitlines()):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = ""
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening.group(1)
        elif line.startswith("## "):
            headings.append((index, line.strip()))

    if fence:
        return ["unclosed_fence"]
    if [title for _, title in headings] != ["## Input", "## Expected behavior"]:
        return ["invalid_headings"]
    start, end = (row for row, _ in headings)
    lines = text.splitlines()
    errors = []
    if not any(line.strip() for line in lines[start + 1:end]):
        errors.append("empty_input")
    if not any(line.strip() for line in lines[end + 1:]):
        errors.append("empty_expectation")
    return errors


def inspect_cases(root: Path) -> list[dict]:
    skill_dir = root / "skills"
    case_dir = root / "skill-tests" / "cases"
    results = {r.name: r for r in skills.validate_all(str(skill_dir))}
    cases = {p.stem: p for p in case_dir.iterdir()
             if p.is_file() and p.suffix == ".md" and not p.name.startswith(".")}
    rows = []
    for name in sorted(results.keys() | cases.keys()):
        errors = []
        if name not in results:
            errors.append("orphan_case")
        elif not results[name].ok:
            errors.append("invalid_skill")
        if name not in cases:
            errors.append("missing_case")
        else:
            errors.extend(case_errors(cases[name]))
        rows.append(dict(name=name, errors=errors, ok=not errors))
    return rows


def check(root: str, as_json: bool) -> int:
    try:
        rows = inspect_cases(Path(root))
    except OSError:
        if as_json:
            return reports.emit("lab check", 1, [], error="unreadable_directories")
        print("Cannot read skills/ or skill-tests/cases/ under the given root.")
        return 1

    passed = sum(row["ok"] for row in rows)
    code = int(not rows or passed != len(rows))
    if as_json:
        return reports.emit("lab check", code, rows,
                            summary=dict(total=len(rows), passed=passed))
    print("Skill Test Lab | static checks only")
    for row in rows:
        status = "PASS" if row["ok"] else "FAIL"
        print(f"[{status}] {row['name']}", ", ".join(row["errors"]))
    print(f"{passed}/{len(rows)} pairs passed" if rows else "No pairs found.")
    return code
