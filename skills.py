"""Skill 发现与校验：`ctk skills list` / `ctk skills validate`。

一个 Skill 就是 skills/<名字>/SKILL.md，文件开头有一段 YAML frontmatter，
至少要写 name 和 description。这是 Codex 官方约定的格式。
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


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
    if not os.path.isdir(skills_dir):
        return []
    names = []
    for entry in sorted(os.listdir(skills_dir)):
        if os.path.isfile(os.path.join(skills_dir, entry, "SKILL.md")):
            names.append(entry)
    return names


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """解析 SKILL.md 开头的 --- frontmatter，返回 (字段, 正文)。

    只解析最简单的 `key: value` 行，不引入 yaml 依赖。
    没有 frontmatter 时返回空字典和全文。
    """
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end == -1:
        return {}, text
    raw = text[4:end]
    body = text[end + 4 :].lstrip("\n")
    fields: dict = {}
    for line in raw.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, body


def validate_skill(skill_path: str) -> SkillResult:
    """校验单个 skill 目录，返回结果。"""
    name = os.path.basename(skill_path.rstrip("/"))
    issues: list[SkillIssue] = []
    skill_file = os.path.join(skill_path, "SKILL.md")

    if not os.path.isfile(skill_file):
        return SkillResult(name, skill_path, False,
                           [SkillIssue("error", "missing SKILL.md")])

    with open(skill_file, encoding="utf-8") as f:
        text = f.read()
    fields, body = _parse_frontmatter(text)

    if not fields:
        issues.append(SkillIssue("error", "missing YAML frontmatter (--- block)"))
    else:
        if not fields.get("name"):
            issues.append(SkillIssue("error", "frontmatter is missing `name`"))
        elif fields["name"] != name:
            issues.append(
                SkillIssue("error",
                           f"frontmatter name `{fields['name']}` != directory `{name}`")
            )
        desc = fields.get("description", "")
        if not desc:
            issues.append(SkillIssue("error", "frontmatter is missing `description`"))
        elif len(desc) > 200:
            issues.append(SkillIssue("warning",
                                     "description is over 200 chars (keep it short)"))

    # 正文至少要有一节工作流程，否则这个 skill 没法照着做。
    if "## " not in body and "#" not in body:
        issues.append(SkillIssue("error", "SKILL.md body has no sections"))
    if "Workflow" not in body and "工作流" not in body and "workflow" not in body:
        issues.append(SkillIssue("warning",
                                 "no workflow section found (add a Workflow)"))

    ok = not any(i.level == "error" for i in issues)
    return SkillResult(name, skill_path, ok, issues)


def validate_all(skills_dir: str) -> list[SkillResult]:
    """校验 skills/ 下的全部 skill。"""
    return [validate_skill(os.path.join(skills_dir, n))
            for n in list_skills(skills_dir)]


def format_validation(results: list[SkillResult]) -> str:
    """把校验结果拼成报告文本。"""
    lines = ["Codex Toolkit — skill validation report", ""]
    for r in results:
        status = "PASS" if r.ok else "FAIL"
        lines.append(f"[{status}] {r.name} ({r.path})")
        for issue in r.issues:
            lines.append(f"  {issue.level.upper()}: {issue.message}")
    passed = sum(1 for r in results if r.ok)
    lines.append("")
    lines.append(f"{passed}/{len(results)} skills passed")
    return "\n".join(lines)
