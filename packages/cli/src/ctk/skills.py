"""Skill 发现与校验：`ctk skills list` / `ctk skills validate`。

一个 Skill 就是 skills/<名字>/SKILL.md，文件开头有一段 YAML frontmatter，
至少要写 name 和 description。这是 Codex 官方约定的格式。
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

import yaml


class SkillValidationError(Exception):
    """SKILL.md 的 frontmatter 或内容不符合规范。"""


@dataclass
class SkillIssue:
    """校验发现的一个问题（error 会让校验失败，warning 不会）。"""

    level: str  # "error" 或 "warning"
    message: str


@dataclass
class SkillResult:
    """一个 Skill 的校验结果。"""

    name: str
    path: str
    ok: bool
    issues: list[SkillIssue] = field(default_factory=list)


def find_skills_dir(start: str | None = None) -> str | None:
    """从 start（默认当前目录）往上找，直到找到含 skills/ 的目录。"""
    here = os.path.abspath(start or os.getcwd())
    while True:
        candidate = os.path.join(here, "skills")
        if os.path.isdir(candidate):
            return candidate
        parent = os.path.dirname(here)
        if parent == here:  # 到根目录了
            return None
        here = parent


def list_skills(skills_dir: str) -> list[str]:
    """列出 skills/ 下所有含 SKILL.md 的子目录名（排序后返回）。"""
    return [
        os.path.basename(path) for path in _iter_skill_dirs(skills_dir)
        if os.path.isfile(os.path.join(path, "SKILL.md"))
    ]


_REQUIRED_FIELDS = ("name", "description")
# 正文里形如 [文字](相对路径) 的引用：跳过网址、锚点和绝对路径，
# 其余相对路径必须真实存在于 skill 目录里。
_REF_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """用 YAML 解析 SKILL.md 开头的 --- frontmatter，返回 (字段, 正文)。

    格式不对时抛 SkillValidationError，绝不静默接受：
    缺少开始分隔符、缺少结束分隔符、YAML 语法错误、
    frontmatter 不是映射、缺少 name / description、
    字段不是非空字符串，都会报错。
    只用 yaml.safe_load，绝不用 yaml.load。
    """
    lines = text.removeprefix("\ufeff").splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise SkillValidationError("Missing YAML frontmatter (--- block)")

    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip() == "---":
            end = i
            break
    if end is None:
        raise SkillValidationError("Missing frontmatter closing delimiter")

    raw_yaml = "\n".join(lines[1:end])
    try:
        metadata = yaml.safe_load(raw_yaml)
    except yaml.YAMLError as exc:
        raise SkillValidationError(f"Invalid YAML: {exc}") from exc
    except (ValueError, OverflowError, RecursionError) as exc:
        # PyYAML can raise ValueError for an invalid calendar date.
        raise SkillValidationError("Invalid YAML value or nesting") from exc

    if not isinstance(metadata, dict):
        raise SkillValidationError("Frontmatter must be a YAML mapping")

    for field in _REQUIRED_FIELDS:
        value = metadata.get(field)
        if not isinstance(value, str) or not value.strip():
            raise SkillValidationError(f"Missing or invalid field: {field}")

    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return metadata, body


def _find_missing_references(skill_dir: str, body: str) -> list[str]:
    """找出正文里引用了但实际不存在的相对路径。"""
    missing = []
    for target in _REF_LINK_RE.findall(body):
        if not target or target.startswith(
            ("http://", "https://", "mailto:", "#", "/")
        ):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        if not os.path.exists(os.path.join(skill_dir, target)):
            missing.append(target)
    return missing


def validate_skill(skill_path: str) -> SkillResult:
    """校验单个 skill 目录，返回结果。"""
    name = os.path.basename(skill_path.rstrip("/"))
    issues: list[SkillIssue] = []
    skill_file = os.path.join(skill_path, "SKILL.md")

    if not os.path.isfile(skill_file):
        return SkillResult(name, skill_path, False,
                           [SkillIssue("error", "missing SKILL.md")])

    try:
        with open(skill_file, encoding="utf-8") as f:
            text = f.read()
    except UnicodeDecodeError:
        return SkillResult(name, skill_path, False,
                           [SkillIssue("error", "Invalid UTF-8 encoding")])
    except OSError as exc:
        message = f"Cannot read SKILL.md: {type(exc).__name__}"
        return SkillResult(name, skill_path, False, [SkillIssue("error", message)])

    if not text.strip():
        return SkillResult(name, skill_path, False,
                           [SkillIssue("error", "SKILL.md is empty")])

    try:
        fields, body = parse_frontmatter(text)
    except SkillValidationError as exc:
        return SkillResult(name, skill_path, False,
                           [SkillIssue("error", str(exc))])

    if fields["name"] != name:
        issues.append(
            SkillIssue("error",
                       f"frontmatter name `{fields['name']}` != directory `{name}`")
        )
    desc = fields["description"]
    if len(desc) > 200:
        issues.append(SkillIssue("warning",
                                 "description is over 200 chars (keep it short)"))

    # 正文至少要有一节工作流程，否则这个 skill 没法照着做。
    if "## " not in body and "#" not in body:
        issues.append(SkillIssue("error", "SKILL.md body has no sections"))
    if "Workflow" not in body and "工作流" not in body and "workflow" not in body:
        issues.append(SkillIssue("warning",
                                 "no workflow section found (add a Workflow)"))

    for target in _find_missing_references(skill_path, body):
        issues.append(
            SkillIssue("error", f"referenced file not found: {target}")
        )

    ok = not any(i.level == "error" for i in issues)
    return SkillResult(name, skill_path, ok, issues)


def _iter_skill_dirs(skills_dir: str):
    """遍历 skills/ 下的每个子目录（跳过隐藏目录）。

    注意：这里不要求子目录里有 SKILL.md —— 没有 SKILL.md 的目录
    也要被校验并报错，否则缺文件的 skill 会被静默跳过（CT-03）。
    """
    with os.scandir(skills_dir) as entries:
        ordered = sorted(entries, key=lambda e: e.name)
    for entry in ordered:
        if entry.is_dir() and not entry.name.startswith("."):
            yield entry.path


def validate_all(skills_dir: str) -> list[SkillResult]:
    """校验 skills/ 下的全部 skill。"""
    return [validate_skill(path) for path in _iter_skill_dirs(skills_dir)]


def get_validation_exit_code(results: list[SkillResult],
                             strict: bool = False) -> int:
    """按校验结果算退出码。

    空目录：默认返回 0（没东西可校验），strict 模式返回 1。
    其余情况：全部通过返回 0，否则返回 1。
    """
    if not results:
        return 1 if strict else 0
    return 0 if all(r.ok for r in results) else 1


def format_validation(results: list[SkillResult]) -> str:
    """把校验结果拼成报告文本。"""
    lines = ["Codex Toolkit — skill validation report", ""]
    if not results:
        # 空目录不能报成 "0/0 skills passed"，那会被误读为全部通过。
        lines.append("No skills found.")
        return "\n".join(lines)
    for r in results:
        status = "PASS" if r.ok else "FAIL"
        lines.append(f"[{status}] {r.name} ({r.path})")
        for issue in r.issues:
            lines.append(f"  {issue.level.upper()}: {issue.message}")
    passed = sum(1 for r in results if r.ok)
    lines.append("")
    lines.append(f"{passed}/{len(results)} skills passed")
    return "\n".join(lines)
