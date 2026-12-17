import pytest

from ctk import cli, skills


@pytest.mark.parametrize("sub", ["validate", "list"])
@pytest.mark.parametrize("kind", ["missing", "file"])
def test_bad_root(tmp_path, capsys, sub, kind):
    root = tmp_path / "wrong"
    if kind == "file":
        root.touch()
    assert cli.main(["skills", sub, "--skills-dir", str(root)]) == 1
    output = capsys.readouterr()
    assert str(root) in output.err
    assert not output.out


def test_list_skips_hidden_and_incomplete(tmp_path, capsys):
    for name in (".hidden", "visible", "incomplete"):
        folder = tmp_path / name
        folder.mkdir()
        if name != "incomplete":
            (folder / "SKILL.md").touch()
    assert cli.main(["skills", "list", "--skills-dir", str(tmp_path)]) == 0
    assert capsys.readouterr().out.splitlines()[1:] == ["  - visible"]
    assert [r.name for r in skills.validate_all(str(tmp_path))] == [
        "incomplete", "visible"
    ]


def test_unreadable_root(tmp_path, monkeypatch, capsys):
    def denied(_):
        raise PermissionError("denied")

    monkeypatch.setattr(skills, "validate_all", denied)
    assert cli.main(["skills", "validate", "--skills-dir", str(tmp_path)]) == 1
    assert "PermissionError" in capsys.readouterr().err


def test_unreadable_skill_is_a_result(tmp_path, monkeypatch):
    (tmp_path / "SKILL.md").touch()

    def denied(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(skills, "open", denied, raising=False)
    result = skills.validate_skill(str(tmp_path))
    assert not result.ok
    assert "PermissionError" in result.issues[0].message
