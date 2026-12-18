"""`ctk` 命令行入口：doctor / skills list / skills validate。

用法：
    ctk doctor                # 检查开发环境
    ctk skills list           # 列出仓库里的 Skills
    ctk skills validate       # 校验全部 Skills 的格式
    ctk skills validate --skills-dir path/to/skills
"""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__, doctor, lab, reports, skills


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ctk", description="Codex Toolkit CLI — doctor and skills for Codex."
    )
    parser.add_argument("--version", action="version", version=f"ctk {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    doctor_p = sub.add_parser("doctor", help="Check your Codex dev environment")

    skills_p = sub.add_parser("skills", help="Manage Codex Skills")
    skills_sub = skills_p.add_subparsers(dest="skills_command", required=True)
    list_p = skills_sub.add_parser("list", help="List available skills")
    list_p.add_argument("--skills-dir", help="Path to the skills/ directory")
    validate_p = skills_sub.add_parser("validate", help="Validate all skills")
    validate_p.add_argument("--skills-dir", default=None,
                            help="Path to the skills/ directory")
    validate_p.add_argument("--strict", action="store_true",
                            help="Fail when the skills directory is empty")
    lab_p = sub.add_parser("lab", help="Check skill and case pairs offline")
    lab_sub = lab_p.add_subparsers(dest="lab_command", required=True)
    check_p = lab_sub.add_parser("check", help="Check case coverage and headings")
    check_p.add_argument("--root", default=".", help="Repository root")
    for command in (doctor_p, validate_p, check_p):
        command.add_argument("--json", action="store_true", help="Print JSON summary")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "lab":
        return lab.check(args.root, args.json)

    if args.command == "doctor":
        checks = doctor.run_all_checks()
        code = int(any(c.level == doctor.CheckLevel.ERROR for c in checks))
        if args.json:
            return reports.environment(checks, code)
        print(doctor.format_report(checks))
        return code

    if args.command == "skills":
        try:
            return run_skills(args)
        except OSError as exc:
            return skills_error(args, "io_error", f"Cannot access skills: {type(exc).__name__}")

    return 0


def skills_error(args: argparse.Namespace, error: str, message: str) -> int:
    if getattr(args, "json", False):
        return reports.emit("skills validate", 1, [], error=error)
    print(message, file=sys.stderr)
    return 1


def run_skills(args: argparse.Namespace) -> int:
    skills_dir = getattr(args, "skills_dir", None)
    if skills_dir is None:
        skills_dir = skills.find_skills_dir()
    if skills_dir is None:
        return skills_error(args, "not_found", "No skills/ directory found.")

    if not os.path.isdir(skills_dir):
        return skills_error(args, "invalid_dir", f"Not a directory: {skills_dir}")

    if args.skills_command == "list":
        names = skills.list_skills(skills_dir)
        if not names:
            print(f"No skills found in {skills_dir}")
        else:
            print(f"Skills in {skills_dir}:")
            for name in names:
                print(f"  - {name}")
        return 0

    results = skills.validate_all(skills_dir)
    code = skills.get_validation_exit_code(results, strict=args.strict)
    if args.json:
        return reports.validation(results, code)
    print(skills.format_validation(results))
    return code


if __name__ == "__main__":
    sys.exit(main())
