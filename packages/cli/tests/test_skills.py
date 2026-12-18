"""Tests for ctk.skills — run with `pytest` from packages/cli/."""

from pathlib import Path

import pytest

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
    assert str(d) in report


# ---- CT-02：YAML Frontmatter 解析 ----

def test_parse_frontmatter_valid():
    fields, body = skills.parse_frontmatter(GOOD_SKILL)
    assert fields["name"] == "code-review"
    assert "Review code" in fields["description"]
    assert "# Code Review" in body


def test_parse_frontmatter_missing_start():
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter("# No frontmatter\n\n## Workflow\n")


def test_parse_frontmatter_missing_end():
    text = "---\nname: code-review\ndescription: x\n\n# No closing delimiter\n"
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter(text)


def test_parse_frontmatter_invalid_yaml():
    text = "---\nname: code-review\ndescription: [unclosed\n---\n\n# Body\n"
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter(text)


def test_parse_frontmatter_not_a_mapping():
    text = "---\n- a\n- b\n---\n\n# Body\n"
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter(text)


def test_parse_frontmatter_missing_name():
    text = "---\ndescription: No name here.\n---\n\n# Body\n"
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter(text)


def test_parse_frontmatter_wrong_field_type():
    text = "---\nname: 123\ndescription: Numeric name.\n---\n\n# Body\n"
    with pytest.raises(skills.SkillValidationError):
        skills.parse_frontmatter(text)


def test_parse_frontmatter_quoted_colon_value():
    # 带冒号的 description 必须能解析：手写 split(":") 会把它切坏。
    text = (
        '---\nname: code-review\n'
        'description: "Review: correctness, style, security."\n---\n\n# Body\n'
    )
    fields, _ = skills.parse_frontmatter(text)
    assert fields["description"] == "Review: correctness, style, security."


def test_validate_invalid_yaml_fails(tmp_path):
    content = "---\nname: broken\ndescription: [unclosed\n---\n\n# Body\n\n## Workflow\n\nDo it.\n"
    d = _write_skill(tmp_path, "broken", content)
    result = skills.validate_skill(str(d))
    assert not result.ok
    assert any("YAML" in i.message for i in result.issues)


def test_validate_empty_skill_file_fails(tmp_path):
    d = _write_skill(tmp_path, "empty", "")
    result = skills.validate_skill(str(d))
    assert not result.ok
    assert any("empty" in i.message.lower() for i in result.issues)


def test_validate_invalid_utf8_fails(tmp_path):
    d = tmp_path / "bad-encoding"
    d.mkdir()
    (d / "SKILL.md").write_bytes(b"---\nname: bad\n\xff\xfe not utf-8\n")
    result = skills.validate_skill(str(d))
    assert not result.ok
    assert any("UTF-8" in i.message for i in result.issues)


def test_validate_missing_reference_fails(tmp_path):
    content = GOOD_SKILL + "\nSee [the helper](scripts/helper.py) for details.\n"
    d = _write_skill(tmp_path, "code-review", content)
    result = skills.validate_skill(str(d))
    assert not result.ok
    assert any("helper.py" in i.message for i in result.issues)


def test_validate_existing_reference_passes(tmp_path):
    d = _write_skill(tmp_path, "code-review", GOOD_SKILL)
    scripts_dir = d / "scripts"
    scripts_dir.mkdir()
    (scripts_dir / "helper.py").write_text("# helper\n", encoding="utf-8")
    content = GOOD_SKILL + "\nSee [the helper](scripts/helper.py) for details.\n"
    (d / "SKILL.md").write_text(content, encoding="utf-8")
    result = skills.validate_skill(str(d))
    assert result.ok


# ---- CT-03：空 Skills 目录误报修复 ----

def test_validate_all_empty_dir(tmp_path):
    assert skills.validate_all(str(tmp_path)) == []


def test_validate_all_only_hidden_files(tmp_path):
    (tmp_path / ".gitkeep").write_text("", encoding="utf-8")
    (tmp_path / ".hidden").mkdir()
    assert skills.validate_all(str(tmp_path)) == []


def test_validate_all_dir_without_valid_skills(tmp_path):
    d = tmp_path / "not-a-skill"
    d.mkdir()
    (d / "README.md").write_text("# hi\n", encoding="utf-8")
    results = skills.validate_all(str(tmp_path))
    assert len(results) == 1
    assert not results[0].ok


def test_validate_all_mixed_valid_and_invalid(tmp_path):
    _write_skill(tmp_path, "code-review", GOOD_SKILL)
    d = tmp_path / "broken"
    d.mkdir()
    (d / "SKILL.md").write_text("# No frontmatter\n", encoding="utf-8")
    results = skills.validate_all(str(tmp_path))
    assert len(results) == 2
    assert sum(1 for r in results if r.ok) == 1


def test_format_validation_empty_dir():
    report = skills.format_validation([])
    assert "No skills found." in report
    assert "0/0 skills passed" not in report


def test_get_validation_exit_code():
    ok = skills.SkillResult("a", "/x/a", True, [])
    bad = skills.SkillResult("b", "/x/b", False,
                             [skills.SkillIssue("error", "boom")])
    assert skills.get_validation_exit_code([]) == 0
    assert skills.get_validation_exit_code([], strict=True) == 1
    assert skills.get_validation_exit_code([ok]) == 0
    assert skills.get_validation_exit_code([ok, bad]) == 1
    assert skills.get_validation_exit_code([ok, bad], strict=True) == 1


def test_indented_delimiter_is_yaml_content():
    text = "---\nname: demo\ndescription: |\n  hello\n  ---\n  world\n---\n## Workflow"
    meta, body = skills.parse_frontmatter(text)
    assert meta["description"].splitlines() == ["hello", "---", "world"]
    assert body == "## Workflow"


def test_indent_cannot_close_header():
    with pytest.raises(skills.SkillValidationError, match="closing delimiter"):
        skills.parse_frontmatter("---\nname: demo\ndescription: x\n  ---\n## Workflow")


def test_invalid_date_does_not_stop_batch(tmp_path):
    _write_skill(tmp_path, "bad", "---\nname: bad\ndescription: 2026-02-31\n---\n# X")
    _write_skill(tmp_path, "code-review", GOOD_SKILL)
    bad, good = skills.validate_all(str(tmp_path))
    assert not bad.ok and "YAML" in bad.issues[0].message
    assert good.ok


def test_bom_crlf_and_trailing_spaces():
    text = "\ufeff---  \r\nname: demo\r\ndescription: sample\r\n---  \r\n# Body"
    meta, body = skills.parse_frontmatter(text)
    assert meta["name"] == "demo"
    assert body == "# Body"
