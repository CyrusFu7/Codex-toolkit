"""Tests for ctk.doctor — run with `pytest` from packages/cli/."""

import subprocess
from types import SimpleNamespace

from ctk import doctor


def _fake_run(returncode=0):
    return lambda *args, **kwargs: SimpleNamespace(returncode=returncode)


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
    assert "1 passed, 0 info, 0 warning(s), 1 error(s)" in report
    assert "[PASS] a" in report
    assert "[ERROR] b" in report


def test_format_report_all_pass():
    checks = [
        doctor.Check("a", True, "ok"),
        doctor.Check("b", True, "ok"),
    ]
    report = doctor.format_report(checks)
    assert "2 passed, 0 info, 0 warning(s), 0 error(s)" in report
    assert "All good!" in report


def test_format_report_counts_info_and_warnings_separately():
    checks = [
        doctor.Check("a", True, "ok"),
        doctor.Check("b", True, "optional", doctor.CheckLevel.INFO),
        doctor.Check("c", True, "hmm", doctor.CheckLevel.WARNING),
    ]
    report = doctor.format_report(checks)
    # INFO / WARNING 不计入 passed，避免 3/3 全部通过的误导。
    assert "1 passed, 1 info, 1 warning(s), 0 error(s)" in report
    assert "3/3 checks passed" not in report


def test_format_report_empty_checks():
    report = doctor.format_report([])
    assert "0 passed, 0 info, 0 warning(s), 0 error(s)" in report
    assert "No checks ran." in report


# ---- CT-01: Codex 登录状态检测 ----

def test_check_codex_login_passes_when_logged_in():
    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=_fake_run(0)
    )
    assert result.ok
    assert result.level == doctor.CheckLevel.PASS


def test_check_codex_login_warns_when_not_logged_in():
    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=_fake_run(1)
    )
    # 未登录只是警告：不让 doctor 直接失败。
    assert result.ok
    assert result.level == doctor.CheckLevel.WARNING


def test_check_codex_login_warns_when_cli_missing():
    result = doctor.check_codex_login(which=lambda name: None)
    assert result.ok
    assert result.level == doctor.CheckLevel.WARNING


def test_check_codex_login_warns_on_timeout():
    def slow_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd=args[0], timeout=10)

    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=slow_run
    )
    assert result.ok
    assert result.level == doctor.CheckLevel.WARNING


def test_check_codex_login_warns_on_os_error():
    def broken_run(*args, **kwargs):
        raise OSError("cannot execute codex")

    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=broken_run
    )
    assert result.ok
    assert result.level == doctor.CheckLevel.WARNING


def test_check_api_key_missing_is_info_not_failure():
    result = doctor.check_api_key(environ={})
    assert result.ok
    assert result.level == doctor.CheckLevel.INFO


def test_check_api_key_set_does_not_leak_value():
    result = doctor.check_api_key(environ={"OPENAI_API_KEY": "sk-secret"})
    assert result.ok
    assert result.level == doctor.CheckLevel.PASS
    assert "sk-secret" not in result.detail
    assert "sk-secret" not in result.line()


def test_get_codex_home_prefers_env_var():
    assert doctor.get_codex_home(environ={"CODEX_HOME": "/tmp/custom-codex"}) == (
        "/tmp/custom-codex"
    )


def test_check_codex_dir_missing_is_info(tmp_path):
    result = doctor.check_codex_dir(codex_home=str(tmp_path / "no-such-dir"))
    assert result.ok
    assert result.level == doctor.CheckLevel.INFO


def test_check_codex_dir_exists_passes(tmp_path):
    codex_home = tmp_path / ".codex"
    codex_home.mkdir()
    result = doctor.check_codex_dir(codex_home=str(codex_home))
    assert result.ok
    assert result.level == doctor.CheckLevel.PASS


def test_check_node_missing_is_warning_not_failure():
    result = doctor.check_node(which=lambda name: None)
    assert result.ok
    assert result.level == doctor.CheckLevel.WARNING


def test_run_all_checks_passes_without_api_key_when_logged_in(monkeypatch):
    """没有 API Key 但已用 ChatGPT 账号登录时，doctor 不应失败。"""
    monkeypatch.setattr(doctor, "check_python",
                        lambda: doctor.Check("python", True, "Python 3.12"))
    monkeypatch.setattr(doctor, "check_command",
                        lambda name, which=None: doctor.Check(name, True, "found"))
    monkeypatch.setattr(doctor, "check_codex_login",
                        lambda **kw: doctor.Check("Codex login", True, "logged in",
                                                  doctor.CheckLevel.PASS))
    monkeypatch.setattr(doctor, "check_api_key",
                        lambda environ=None: doctor.Check("OPENAI_API_KEY", True,
                                                          "not set (optional)",
                                                          doctor.CheckLevel.INFO))
    monkeypatch.setattr(doctor, "check_node",
                        lambda which=None: doctor.Check("node", True, "found"))
    monkeypatch.setattr(doctor, "check_codex_dir",
                        lambda **kw: doctor.Check("codex config dir", True, "exists"))
    checks = doctor.run_all_checks()
    assert all(c.ok for c in checks)


def test_run_all_checks_fails_when_core_tool_missing(monkeypatch):
    """核心工具（git）缺失时，doctor 必须失败。"""
    monkeypatch.setattr(doctor, "check_python",
                        lambda: doctor.Check("python", True, "Python 3.12"))
    monkeypatch.setattr(doctor, "check_command",
                        lambda name, which=None: doctor.Check(
                            name, name != "git", "found" if name != "git" else "missing"))
    monkeypatch.setattr(doctor, "check_codex_login",
                        lambda **kw: doctor.Check("Codex login", True, "logged in",
                                                  doctor.CheckLevel.PASS))
    monkeypatch.setattr(doctor, "check_api_key",
                        lambda environ=None: doctor.Check("OPENAI_API_KEY", True, "set"))
    monkeypatch.setattr(doctor, "check_node",
                        lambda which=None: doctor.Check("node", True, "found"))
    monkeypatch.setattr(doctor, "check_codex_dir",
                        lambda **kw: doctor.Check("codex config dir", True, "exists"))
    checks = doctor.run_all_checks()
    assert not all(c.ok for c in checks)


# ---- CT-01-R2：命令调用细节 ----

def test_check_codex_login_calls_exact_command_with_timeout():
    calls = []

    def spy_run(*args, **kwargs):
        calls.append((args, kwargs))
        return SimpleNamespace(returncode=0)

    doctor.check_codex_login(which=lambda name: "/usr/local/bin/codex", run=spy_run)
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] == ["codex", "login", "status"]
    assert kwargs["timeout"] == 10
    assert kwargs["capture_output"] is True
    assert kwargs["text"] is True


def test_check_codex_login_nonzero_is_never_pass():
    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=_fake_run(1)
    )
    assert result.level != doctor.CheckLevel.PASS
    assert result.level == doctor.CheckLevel.WARNING


def test_check_codex_login_does_not_leak_command_output():
    """即使命令输出里带敏感内容，也绝不能出现在报告里。"""

    def leaky_run(*args, **kwargs):
        return SimpleNamespace(returncode=1, stdout="sk-secret-key-123")

    result = doctor.check_codex_login(
        which=lambda name: "/usr/local/bin/codex", run=leaky_run
    )
    assert "sk-secret-key-123" not in result.detail
    assert "sk-secret-key-123" not in result.line()


def test_run_all_checks_codex_cli_missing_is_core_error(monkeypatch):
    """run_all_checks 里 Codex CLI 缺失时，核心检查必须报 ERROR。"""
    monkeypatch.setattr(doctor, "check_python",
                        lambda: doctor.Check("python", True, "Python 3.12"))

    def fake_command(name, which=None):
        if name == "codex":
            return doctor.Check("codex", False, "`codex` not found in PATH")
        return doctor.Check(name, True, "found")

    monkeypatch.setattr(doctor, "check_command", fake_command)
    monkeypatch.setattr(doctor, "check_codex_login",
                        lambda **kw: doctor.Check("Codex login", True,
                                                  "Codex CLI is not installed",
                                                  doctor.CheckLevel.WARNING))
    monkeypatch.setattr(doctor, "check_api_key",
                        lambda environ=None: doctor.Check("OPENAI_API_KEY", True, "set"))
    monkeypatch.setattr(doctor, "check_node",
                        lambda which=None: doctor.Check("node", True, "found"))
    monkeypatch.setattr(doctor, "check_codex_dir",
                        lambda **kw: doctor.Check("codex config dir", True, "exists"))
    checks = doctor.run_all_checks()
    codex_check = next(c for c in checks if c.name == "codex")
    assert codex_check.level == doctor.CheckLevel.ERROR
    assert not codex_check.ok
    assert not all(c.ok for c in checks)
