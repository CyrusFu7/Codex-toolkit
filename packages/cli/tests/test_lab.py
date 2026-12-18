import json

import pytest

from ctk import cli

CASE = "## Input\n\nSample\n\n## Expected behavior\n\nExplain it.\n"


@pytest.fixture
def pair(tmp_path):
    folder = tmp_path / "skills" / "demo"
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(
        "---\nname: demo\ndescription: Demo\n---\n## Workflow\nRead it.\n",
        encoding="utf-8")
    cases = tmp_path / "skill-tests" / "cases"
    cases.mkdir(parents=True)
    path = cases / "demo.md"
    path.write_text(CASE, encoding="utf-8")
    return path


def run(root, capsys, code):
    args = ["lab", "check", "--root", str(root)]
    assert cli.main(args) == code
    assert "Traceback" not in capsys.readouterr().out
    assert cli.main(args + ["--json"]) == code
    data = json.loads(capsys.readouterr().out)
    assert data["command"] == "lab check" and data["exit_code"] == code
    return data


def test_good_pair(tmp_path, pair, capsys):
    assert run(tmp_path, capsys, 0)["summary"] == {"total": 1, "passed": 1}


@pytest.mark.parametrize("body,issue", [
    ("", "invalid_headings"),
    (CASE + CASE, "invalid_headings"),
    (CASE.replace("Sample", ""), "empty_input"),
    (CASE.replace("Explain it.", ""), "empty_expectation"),
    (CASE.replace("Sample", "```"), "unclosed_fence"),
    ("```md\n" + CASE + "```", "invalid_headings"),
])
def test_bad_case(tmp_path, pair, capsys, body, issue):
    pair.write_text(body, encoding="utf-8")
    assert issue in run(tmp_path, capsys, 1)["items"][0]["errors"]


def test_heading_in_code_is_ignored(tmp_path, pair, capsys):
    pair.write_text(CASE.replace("Sample", "~~~md\n## Input\n~~~"), encoding="utf-8")
    run(tmp_path, capsys, 0)


def test_wrong_case_name(tmp_path, pair, capsys):
    pair.rename(pair.with_name("other.md"))
    rows = run(tmp_path, capsys, 1)["items"]
    assert [r["errors"] for r in rows] == [["missing_case"], ["orphan_case"]]


def test_invalid_skill(tmp_path, pair, capsys):
    (tmp_path / "skills" / "demo" / "SKILL.md").unlink()
    assert run(tmp_path, capsys, 1)["items"][0]["errors"] == ["invalid_skill"]


def test_invalid_encoding(tmp_path, pair, capsys):
    pair.write_bytes(b"\xff")
    assert run(tmp_path, capsys, 1)["items"][0]["errors"] == ["unreadable_case"]


def test_empty(tmp_path, capsys):
    (tmp_path / "skills").mkdir()
    (tmp_path / "skill-tests" / "cases").mkdir(parents=True)
    assert run(tmp_path, capsys, 1)["summary"]["total"] == 0


def test_missing_root(tmp_path, capsys):
    assert run(tmp_path, capsys, 1)["error"] == "unreadable_directories"
