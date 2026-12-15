"""Environment checks for `ctk doctor`.

每个检查返回一个 Check 结果：名字、是否通过、详情。
检查函数都接受可注入的参数，方便写测试（见 tests/test_doctor.py）。
注意：我们只报告环境变量“有没有设置”，绝不打印它的值。
"""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass


@dataclass
class Check:
    """一次检查的结果。"""

    name: str
    ok: bool
    detail: str

    def line(self) -> str:
        mark = "PASS" if self.ok else "FAIL"
        return f"[{mark}] {self.name}: {self.detail}"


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


def check_codex_dir(home: str | None = None) -> Check:
    """检查 ~/.codex 配置目录是否存在（Codex 跑过一次就会有）。"""
    home = home if home is not None else os.path.expanduser("~")
    path = os.path.join(home, ".codex")
    if os.path.isdir(path):
        return Check("~/.codex", True, f"config dir exists at {path}")
    return Check("~/.codex", False, f"no config dir at {path} (run `codex` once)")


def run_all_checks() -> list[Check]:
    """跑全部检查，返回结果列表。"""
    return [
        check_python(),
        check_command("git"),
        check_command("node"),
        check_command("codex"),
        check_env("OPENAI_API_KEY"),
        check_codex_dir(),
    ]


def format_report(checks: list[Check]) -> str:
    """把检查结果拼成一份人类可读的报告。"""
    lines = ["Codex Toolkit doctor — environment report", ""]
    lines += [c.line() for c in checks]
    passed = sum(1 for c in checks if c.ok)
    lines.append("")
    lines.append(f"{passed}/{len(checks)} checks passed")
    if passed == len(checks):
        lines.append("All good! Your Codex environment is ready.")
    else:
        lines.append("Some checks failed — see FAIL lines above.")
    return "\n".join(lines)
