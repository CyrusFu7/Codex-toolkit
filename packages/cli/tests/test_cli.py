"""Tests for ctk.cli — run with `pytest` from packages/cli/."""

from ctk import cli

GOOD_SKILL = """---
name: code-review
description: Review code for correctness, style, and security issues.
---

# Code Review

## Workflow

1. Read the diff.
2. Point out real bugs first.
3. Suggest a concrete fix.
"""


def test_validate_empty_dir_exit_zero_by_default(tmp_path, capsys):
    rc = cli.main(["skills", "validate", "--skills-dir", str(tmp_path)])
    assert rc == 0
    assert "No skills found." in capsys.readouterr().out


def test_validate_empty_dir_strict_exit_nonzero(tmp_path, capsys):
    rc = cli.main(["skills", "validate", "--skills-dir", str(tmp_path), "--strict"])
    assert rc == 1
    assert "No skills found." in capsys.readouterr().out


def test_validate_valid_skill_exit_zero(tmp_path):
    d = tmp_path / "code-review"
    d.mkdir()
    (d / "SKILL.md").write_text(GOOD_SKILL, encoding="utf-8")
    rc = cli.main(["skills", "validate", "--skills-dir", str(tmp_path)])
    assert rc == 0


def test_validate_invalid_skill_exit_nonzero(tmp_path):
    d = tmp_path / "broken"
    d.mkdir()
    (d / "SKILL.md").write_text("# No frontmatter\n", encoding="utf-8")
    rc = cli.main(["skills", "validate", "--skills-dir", str(tmp_path)])
    assert rc == 1
