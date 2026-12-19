# Codex Toolkit

[![CI](https://github.com/CyrusFu7/Codex-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/CyrusFu7/Codex-toolkit/actions/workflows/ci.yml)
[![Free skill pack on Agensi](https://img.shields.io/badge/Agensi-Free%20skill%20pack-2563eb)](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests)

Use [Codex](https://developers.openai.com/codex/) to review a diff with file and line references, reproduce a bug, or write tests for edge cases. This MIT-licensed toolkit includes three skills and an optional Python CLI for checking your setup and skill files.

**Try it on a one-line bug.** Changing `a / b` to `a // b` still passes a test for `6 / 3`. Which test catches the regression? [Run the four-test example](docs/division-example.md) or [try the free skills on Agensi](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests).

> 🇨🇳 中文版：[README.zh-CN.md](README.zh-CN.md)

## What is in v0.2.0

| Part | What it does |
| --- | --- |
| **Toolkit CLI (`ctk`)** | `ctk doctor` checks your environment (Python, Git, Codex CLI and login status); `ctk skills list` / `ctk skills validate` manage Skills. |
| **Toolkit Skills** | Three reusable Codex Skills: `code-review`, `bug-investigator`, `test-generator`. [Get the free skill pack on Agensi](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests) |
| **Skill Test Lab (offline preview)** | Check the three skills against their matching case files and required sections. |

The preview checks file structure. It does not run prompts or score responses.

## Quickstart

```bash
git clone https://github.com/CyrusFu7/codex-toolkit.git
cd codex-toolkit
python -m venv .venv
source .venv/bin/activate
python -m pip install -e packages/cli
ctk --version
ctk skills list --skills-dir skills
ctk skills validate --skills-dir skills --strict
ctk lab check --root .
```

These Bash commands require Python 3.9+ and Git. Installation pulls in PyYAML.
If you install the release wheel, download the matching source archive for the skills.

## Upgrading from v0.1.1

Start both YAML frontmatter delimiters at column one. Indented `---` lines
inside multiline descriptions remain part of the text. Invalid dates fail
the affected skill while validation continues. Run the lab from the project
root or pass the repository directory with `--root`.

## Upgrading from v0.1.0

Explicit skill paths resolve from the working directory. Both `skills list` and
`skills validate` exit with `1` for a missing path, a regular file or an unreadable
directory. From `packages/cli`, omit `--skills-dir` to search upward or pass
`--skills-dir ../../skills`. An empty directory passes validation by default
and fails with `--strict`. See the [changelog](CHANGELOG.md).

## Environment checks

`ctk doctor` runs `codex login status` to check authentication. A missing Codex
CLI is an error. Missing login or Node.js triggers a warning. The API key
value stays private.

## Example: `ctk skills validate`

```text
Codex Toolkit — skill validation report

[PASS] bug-investigator (skills/bug-investigator)
[PASS] code-review (skills/code-review)
[PASS] test-generator (skills/test-generator)

3/3 skills passed
```

## Skills

| Skill | Use it when |
| --- | --- |
| `code-review` | You want a second pair of eyes on a diff or PR before merging. |
| `bug-investigator` | Something is broken and you need the root cause, not a guess. |
| `test-generator` | New code has no tests, or you want edge cases covered. |

Each skill follows Codex's standard format: a `SKILL.md` with YAML
frontmatter (`name`, `description`), a concrete workflow, and honest
scope limits. See [docs/getting-started.md](docs/getting-started.md).

## Tests

```bash
python -m pip install -e 'packages/cli[dev]'
python -m pytest packages/cli/tests -q
ctk skills validate --skills-dir skills --strict
ctk lab check --root .
```

Run these commands from the repository root. CI also validates the bundled
skills in strict mode and tests the wheel in an isolated environment.

## Offline skill and case checks

Run `ctk lab check --root .` from the repository root. Each visible skill
needs a matching Markdown case with nonempty Input and Expected behavior
sections. The checker runs locally and does not score responses.
Use `ctk doctor --json`, `ctk skills validate --strict --json` or
`ctk lab check --root . --json` for machine-readable results.

## Roadmap

- **v0.2.0 (this release)** adds JSON reports and offline case checks. Reviewing answer quality remains a manual step.
- **v0.3.0:** Community — open Issues and PRs, contribution guide,
  community-submitted Skills, GitHub Releases.
- **v0.4.0:** Ecosystem — more languages, optional MCP integration,
  plugin distribution, Skill quality leaderboard.

## Contributing

Contributions are welcome — even a single Skill counts. See
[CONTRIBUTING.md](CONTRIBUTING.md) and our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

MIT — see [LICENSE](LICENSE).
