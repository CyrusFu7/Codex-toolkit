"""Tests for ctk.doctor — run with `pytest` from packages/cli/."""

from ctk import doctor


def test_check_python_passes_for_new_version():
    result = doctor.check_python((3, 12, 3))
    assert result.ok
    assert "3.12.3" in result.detail


def test_check_python_fails_for_old_version():
    result = doctor.check_python((3, 8, 0))
    assert not result.ok


def test_check_command_found():
    result = doctor.check_command("git", which=lambda name: "/usr/bin/git")
    assert result.ok
    assert "/usr/bin/git" in result.detail


def test_check_command_missing():
    result = doctor.check_command("no-such-tool", which=lambda name: None)
    assert not result.ok


def test_check_env_set_does_not_leak_value():
    result = doctor.check_env("OPENAI_API_KEY", environ={"OPENAI_API_KEY": "sk-secret"})
    assert result.ok
    # 报告里绝不能出现密钥本身。
    assert "sk-secret" not in result.detail
    assert "sk-secret" not in result.line()


def test_check_env_missing():
    result = doctor.check_env("OPENAI_API_KEY", environ={})
    assert not result.ok


def test_format_report_counts_passes():
    checks = [doctor.Check("a", True, "ok"), doctor.Check("b", False, "nope")]
    report = doctor.format_report(checks)
    assert "1/2 checks passed" in report
    assert "[PASS] a" in report
    assert "[FAIL] b" in report
