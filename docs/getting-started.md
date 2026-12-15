# Getting started with Codex Toolkit

This guide gets you from zero to a working `ctk doctor` run in a few
minutes. You need Python 3.9 or newer and `git`.

## 1. Clone the repository

```bash
git clone https://github.com/CyrusFu7/codex-toolkit.git
cd codex-toolkit
```

## 2. Install the CLI

```bash
pip install -e packages/cli
```

This installs the `ctk` command using only the Python standard library —
no extra dependencies.

## 3. Check your environment

```bash
ctk doctor
```

You will see one line per check (`PASS` / `FAIL`) plus a summary, for
example `5/6 checks passed`. Fix the `FAIL` lines: install the missing
tool, or set the missing environment variable. Note that `ctk` only
reports whether `OPENAI_API_KEY` is set — it never prints the key.

## 4. List and validate the Skills

```bash
ctk skills list
ctk skills validate
```

Skills live in `skills/<name>/SKILL.md`. Each one has a YAML
frontmatter block (`name`, `description`) and a workflow section.
`validate` checks the format; a skill with an `error` fails the check.

## 5. Use a Skill with Codex

Point Codex at a skill directory, for example:

```bash
codex --skills skills/code-review
```

Then ask Codex to review a change. The skill tells it how to work:
read the diff first, verify before claiming a bug, and report findings
with file and line references.

## 6. Run the tests

```bash
cd packages/cli
python -m pytest -q
```

All tests should pass. If one fails, please open an issue with the
failing output.
