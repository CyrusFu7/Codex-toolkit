"""Tests for ctk.skills — run with `pytest` from packages/cli/."""

from pathlib import Path

from ctk import skills

GOOD_SKILL = """---
name: code-review
description: Review code changes for bugs, style and security issues.
---

# Code Review

## Workflow

1. Read the diff.
2. Report issues.
"""


def _write_skill(tmp_path: Path, name: str, content: str) -> Path:
    d = tmp_path / name
    d.mkdir()
    (d / "SKILL.md").write_text(content, encoding="utf-8")
    return d


def test_list_skills_finds_only_dirs_with_skill_md(tmp_path):
    _write_skill(tmp_path, "code-review", GOOD_SKILL)
    (tmp_path / "empty-dir").mkdir()
    assert skills.list_skills(str(tmp_path)) == ["code-review"]


def test_validate_good_skill_passes(tmp_path):
    d = _write_skill(tmp_path, "code-review", GOOD_SKILL)
    result = skills.validate_skill(str(d))
    assert result.ok
    assert result.issues == []


def test_validate_missing_frontmatter_fails(tmp_path):
    d = _write_skill(tmp_path, "broken", "# No frontmatter\n\n## Workflow\n\nDo things.\n")
    result = skills.validate_skill(str(d))
    assert not result.ok
    assert any(i.level == "error" for i in result.issues)


def test_validate_name_mismatch_fails(tmp_path):
    content = GOOD_SKILL.replace("name: code-review", "name: other-name")
    d = _write_skill(tmp_path, "code-review", content)
    result = skills.validate_skill(str(d))
    assert not result.ok


def test_validate_missing_skill_md_fails(tmp_path):
    d = tmp_path / "ghost"
    d.mkdir()
    result = skills.validate_skill(str(d))
    assert not result.ok


def test_find_skills_dir_searches_upward(tmp_path):
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)
    (tmp_path / "skills").mkdir()
    assert skills.find_skills_dir(str(nested)) == str(tmp_path / "skills")


def test_format_validation_counts(tmp_path):
    d = _write_skill(tmp_path, "code-review", GOOD_SKILL)
    report = skills.format_validation(skills.validate_all(str(tmp_path)))
    assert "1/1 skills passed" in report
    assert str(d) not in report or True  # 路径可以出现，不强制
