"""Environment checks for `ctk doctor`.

每个检查返回一个 Check 结果：名字、是否通过、详情。
检查函数都接受可注入的参数，方便写测试（见 tests/test_doctor.py）。
注意：我们只报告环境变量“有没有设置”，绝不打印它的值。

级别说明（CT-01）：
- ERROR：核心依赖缺失，doctor 失败（Python、Git、Codex CLI）。
- WARNING：可选能力缺失，不让 doctor 失败（未登录、Node 缺失）。
- INFO：纯提示信息（API Key 未设置、配置目录不存在）。
- PASS：检查通过。

登录状态以 `codex login status` 的实际结果为准：没有设置
OPENAI_API_KEY 不代表没有登录（也可以用 ChatGPT 账号登录），
~/.codex 存在也不代表已经登录。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum


class CheckLevel(str, Enum):
    """检查结果的级别：只有 ERROR 会让 doctor 失败。"""

    PASS = "PASS"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


@dataclass
class Check:
    """一次检查的结果。"""

    name: str
    ok: bool
    detail: str
    level: CheckLevel | None = None

    def __post_init__(self) -> None:
        if self.level is None:
            self.level = CheckLevel.PASS if self.ok else CheckLevel.ERROR

    def line(self) -> str:
        return f"[{self.level.value}] {self.name}: {self.detail}"


# doctor 要求的最老 Python 版本
MIN_PYTHON = (3, 9)


def check_python(version_info: tuple[int, ...] | None = None) -> Check:
    """检查 Python 版本是否 >= 3.9。"""
    version_info = version_info if version_info is not None else sys.version_info
    ver = ".".join(str(v) for v in version_info[:3])
    if version_info[:2] >= MIN_PYTHON:
        return Check("python", True, f"Python {ver} (>= 3.9)")
    return Check("python", False, f"Python {ver} 太旧，需要 >= 3.9")


def check_command(name: str, which=None) -> Check:
    """检查某个命令行工具是否装了（which 找不到就返回 FAIL）。"""
    which = which if which is not None else shutil.which
    path = which(name)
    if path:
        return Check(name, True, f"found at {path}")
    return Check(name, False, f"`{name}` not found in PATH")


def check_env(name: str, environ: dict | None = None) -> Check:
    """检查环境变量是否已设置（只看有无，不打印值）。"""
    environ = environ if environ is not None else os.environ
    if environ.get(name):
        return Check(name, True, "set")
    return Check(name, False, f"{name} is not set")


def check_api_key(environ: dict | None = None) -> Check:
    """检查 OPENAI_API_KEY：可选信息，未设置不代表未登录。

    Codex 也可以用 ChatGPT 账号登录，所以缺失 API Key 只报 INFO，
    绝不让 doctor 因此失败。
    """
    environ = environ if environ is not None else os.environ
    if environ.get("OPENAI_API_KEY"):
        return Check("OPENAI_API_KEY", True, "set")
    return Check(
        "OPENAI_API_KEY",
        True,
        "not set (optional — ChatGPT account login also works)",
        CheckLevel.INFO,
    )


def check_node(which=None) -> Check:
    """检查 Node.js：可选依赖，只在通过 npm 安装 Codex 时才需要。"""
    which = which if which is not None else shutil.which
    path = which("node")
    if path:
        return Check("node", True, f"found at {path}")
    return Check(
        "node",
        True,
        "not found (only needed to install Codex via npm)",
        CheckLevel.WARNING,
    )


def get_codex_home(environ: dict | None = None) -> str:
    """返回 Codex 配置目录：优先用 CODEX_HOME，否则 ~/.codex。"""
    environ = environ if environ is not None else os.environ
    return environ.get("CODEX_HOME") or os.path.join(
        os.path.expanduser("~"), ".codex"
    )


def check_codex_dir(codex_home: str | None = None,
                    environ: dict | None = None) -> Check:
    """检查 Codex 配置目录是否存在：纯信息提示，不影响成败。"""
    path = codex_home or get_codex_home(environ)
    if os.path.isdir(path):
        return Check("codex config dir", True, f"config dir exists at {path}")
    return Check(
        "codex config dir",
        True,
        f"no config dir at {path} (info only — login is checked separately)",
        CheckLevel.INFO,
    )


def check_codex_login(which=None, run=None) -> Check:
    """用 `codex login status` 检查真实登录状态。

    - Codex CLI 不存在：WARNING（CLI 本身的缺失由 check_command 报 ERROR）。
    - 命令超时 / 无法执行：WARNING。
    - 返回码为 0：PASS（已登录）。
    - 其他返回码：WARNING（无法确认登录状态，不虚报成功）。
    """
    which = which if which is not None else shutil.which
    if not which("codex"):
        return Check(
            "Codex login",
            True,
            "Codex CLI is not installed",
            CheckLevel.WARNING,
        )

    run = run if run is not None else subprocess.run
    try:
        result = run(
            ["codex", "login", "status"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return Check(
            "Codex login",
            True,
            "login status check timed out",
            CheckLevel.WARNING,
        )
    except OSError:
        return Check(
            "Codex login",
            True,
            "unable to execute Codex CLI",
            CheckLevel.WARNING,
        )

    if result.returncode == 0:
        return Check("Codex login", True, "Codex is logged in")
    return Check(
        "Codex login",
        True,
        "Codex login status could not be confirmed",
        CheckLevel.WARNING,
    )


def run_all_checks() -> list[Check]:
    """跑全部检查，返回结果列表。"""
    return [
        check_python(),
        check_command("git"),
        check_command("codex"),
        check_codex_login(),
        check_api_key(),
        check_node(),
        check_codex_dir(),
    ]


def format_report(checks: list[Check]) -> str:
    """把检查结果拼成一份人类可读的报告。

    汇总按级别分别统计：只有真正 PASS 的才计入 passed，
    INFO / WARNING / ERROR 各自计数，避免 "7/7 checks passed"
    掩盖警告和提示（CT-01-R1）。
    """
    lines = ["Codex Toolkit doctor — environment report", ""]
    lines += [c.line() for c in checks]
    passed = sum(1 for c in checks if c.level == CheckLevel.PASS)
    infos = sum(1 for c in checks if c.level == CheckLevel.INFO)
    warnings = sum(1 for c in checks if c.level == CheckLevel.WARNING)
    errors = sum(1 for c in checks if c.level == CheckLevel.ERROR)
    lines.append("")
    lines.append(
        f"{passed} passed, {infos} info, "
        f"{warnings} warning(s), {errors} error(s)"
    )
    if not checks:
        lines.append("No checks ran.")
    elif errors:
        lines.append("Some checks failed — see ERROR lines above.")
    elif warnings:
        lines.append(
            f"All core checks passed, with {warnings} warning(s) — "
            "see WARNING lines above."
        )
    else:
        lines.append("All good! Your Codex environment is ready.")
    return "\n".join(lines)
