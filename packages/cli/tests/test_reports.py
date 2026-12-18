import json

import pytest

from ctk import cli, doctor, skills


def read_json(capsys, args, expected):
    assert cli.main([*args, "--json"]) == expected
    stream = capsys.readouterr()
    assert not stream.err
    assert "private-marker" not in stream.out
    data = json.loads(stream.out)
    assert data["schema_version"] == 1
    assert data["exit_code"] == expected
    return data


@pytest.mark.parametrize("level,code", [("WARNING", 0), ("INFO", 0), ("ERROR", 1)])
def test_doctor_summary(monkeypatch, capsys, level, code):
    check = doctor.Check("login", code == 0, "private-marker", doctor.CheckLevel(level))
    monkeypatch.setattr(doctor, "run_all_checks", lambda: [check])
    data = read_json(capsys, ["doctor"], code)
    assert data["command"] == "doctor"
    assert data["summary"][level] == 1
    assert data["items"] == [{"name": "login", "level": level}]
    assert cli.main(["doctor"]) == code


@pytest.mark.parametrize("strict,code", [(False, 0), (True, 1)])
def test_empty_json(tmp_path, capsys, strict, code):
    args = ["skills", "validate", "--skills-dir", str(tmp_path)]
    data = read_json(capsys, args + (["--strict"] if strict else []), code)
    assert data["summary"] == {"total": 0, "passed": 0}
    assert data["items"] == []


def test_dir_error_json(tmp_path, capsys):
    args = ["skills", "validate", "--skills-dir", str(tmp_path / "private-marker")]
    assert read_json(capsys, args, 1)["error"] == "invalid_dir"


def test_invalid_yaml_not_echoed(tmp_path, capsys):
    folder = tmp_path / "bad"
    folder.mkdir()
    (folder / "SKILL.md").write_text("---\nname: [private-marker\n---", encoding="utf-8")
    data = read_json(capsys, ["skills", "validate", "--skills-dir", str(tmp_path)], 1)
    assert data["items"] == [{"name": "bad", "ok": False, "errors": 1, "warnings": 0}]


def test_warning_json(monkeypatch, capsys, tmp_path):
    item = skills.SkillResult("ok", "private-marker", True,
                              [skills.SkillIssue("warning", "private-marker")])
    monkeypatch.setattr(skills, "validate_all", lambda path: [item])
    data = read_json(capsys, ["skills", "validate", "--skills-dir", str(tmp_path)], 0)
    assert data["summary"]["passed"] == 1
    assert data["items"][0]["warnings"] == 1
