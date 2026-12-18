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
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e 'packages/cli[dev]'
```

This Bash example installs `ctk`, PyYAML and pytest for development.

## 3. Check your environment

```bash
ctk doctor
```

Review `PASS`, `INFO`, `WARNING` and `ERROR` separately. Only `ERROR`
fails doctor. The CLI checks login via `codex login status`. It reports
only whether `OPENAI_API_KEY` is set.

## 4. List and validate the Skills

```bash
ctk skills list
ctk skills validate
```

Skills live in `skills/<name>/SKILL.md`. Each one has a YAML
frontmatter block (`name`, `description`) and a workflow section.
`validate` checks the format; a skill with an `error` fails the check.

## 5. Use a Skill with Codex

In a Codex session at the repository root, try this prompt on a
local change you are allowed to share.

> Read skills/code-review/SKILL.md and follow its workflow to review
> my unstaged diff. Report findings with file and line references.
> Do not edit files.

## 6. Run the tests

```bash
python -m pytest packages/cli/tests -q
ctk skills validate --skills-dir skills --strict
```

All tests should pass. If one fails, please open an issue with the
failing output.

## 7. Machine-readable summaries on the development branch

Use `ctk doctor --json` or `ctk skills validate --strict --json`.
Each prints one JSON object with `schema_version` (1), `command`,
`exit_code`, `items` and a `summary` or directory `error`.
The exit status matches text mode. Invalid arguments still use argparse
and exit 2. Skill names are visible. For detailed diagnostics rerun in
text mode locally and review any paths or file excerpts before sharing.

## 8. Offline Skill Test Lab on the development branch

Run `ctk lab check --root .` or add `--json`. Every visible skill
directory must validate and have one matching `skill-tests/cases/<name>.md`.
Use exactly two H2 headings, `## Input` followed by `## Expected behavior`,
with nonblank content under each. Use H3 for subsections. Hidden entries
are skipped. Empty sets, missing pairs and unreadable cases fail the run.
The check does not run prompts or evaluate model output.
