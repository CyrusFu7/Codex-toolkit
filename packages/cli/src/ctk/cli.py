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

from . import __version__, doctor, skills


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ctk", description="Codex Toolkit CLI — doctor and skills for Codex."
    )
    parser.add_argument("--version", action="version", version=f"ctk {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check your Codex dev environment")

    skills_p = sub.add_parser("skills", help="Manage Codex Skills")
    skills_sub = skills_p.add_subparsers(dest="skills_command", required=True)
    list_p = skills_sub.add_parser("list", help="List available skills")
    list_p.add_argument("--skills-dir", help="Path to the skills/ directory")
    validate_p = skills_sub.add_parser("validate", help="Validate all skills")
    validate_p.add_argument("--skills-dir", default=None,
                            help="Path to the skills/ directory")
    validate_p.add_argument("--strict", action="store_true",
                            help="Fail when the skills directory is empty")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "doctor":
        checks = doctor.run_all_checks()
        print(doctor.format_report(checks))
        # 有任何一项 FAIL 就返回非零退出码，方便 CI 判断。
        return 0 if all(c.ok for c in checks) else 1

    if args.command == "skills":
        try:
            return run_skills(args)
        except OSError as exc:
            print(f"Cannot access skills: {type(exc).__name__}", file=sys.stderr)
            return 1

    return 0


def run_skills(args: argparse.Namespace) -> int:
    skills_dir = getattr(args, "skills_dir", None)
    if skills_dir is None:
        skills_dir = skills.find_skills_dir()
    if skills_dir is None:
        print("No skills/ directory found (searched upward from current dir).")
        return 1

    if not os.path.isdir(skills_dir):
        print(f"Not a directory: {skills_dir}", file=sys.stderr)
        return 1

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
    print(skills.format_validation(results))
    return skills.get_validation_exit_code(
        results, strict=getattr(args, "strict", False))


if __name__ == "__main__":
    sys.exit(main())
