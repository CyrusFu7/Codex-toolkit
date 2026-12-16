# Codex Toolkit

[![CI](https://github.com/CyrusFu7/Codex-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/CyrusFu7/Codex-toolkit/actions/workflows/ci.yml)

An open-source efficiency toolkit for [Codex](https://developers.openai.com/codex/) developers.

**Core idea:** make Codex more reliable, more efficient, and easier to use —
so developers don't have to configure their AI dev environment from scratch
every time.

> 🇨🇳 中文版：[README.zh-CN.md](README.zh-CN.md)

## What is in v0.1.0

| Part | What it does |
| --- | --- |
| **Toolkit CLI (`ctk`)** | `ctk doctor` checks your environment (Python, git, node, Codex CLI, API key); `ctk skills list` / `ctk skills validate` manage Skills. |
| **Toolkit Skills** | Three reusable Codex Skills: `code-review`, `bug-investigator`, `test-generator`. |
| **Skill Test Lab (lite)** | One test case per skill in `skill-tests/cases/`, plus a real validation report in `skill-tests/reports/`. |

Phases 2–4 from the roadmap (full Skill Test Lab, community, ecosystem)
are **not** in this release yet. See [Roadmap](#roadmap).

## Quickstart

```bash
git clone https://github.com/CyrusFu7/codex-toolkit.git
cd codex-toolkit
pip install -e packages/cli
ctk doctor
```

Requires Python 3.9+ and `git`. The CLI uses only the Python standard
library — no third-party dependencies.

## Example: `ctk doctor`

Real output from a Linux machine (2026-12-15, ctk 0.1.0). The two `FAIL`
lines here are expected on a fresh machine: no `OPENAI_API_KEY` was set
and Codex had never been run there, so there was no `~/.codex` directory
yet.

```text
Codex Toolkit doctor — environment report

[PASS] python: Python 3.12.3 (>= 3.9)
[PASS] git: found at /usr/bin/git
[PASS] node: found at /usr/bin/node
[PASS] codex: found at /opt/hatch-image/bin/codex
[FAIL] OPENAI_API_KEY: OPENAI_API_KEY is not set
[FAIL] ~/.codex: no config dir at /home/hatch/.codex (run `codex` once)

4/6 checks passed
Some checks failed — see FAIL lines above.
```

`ctk` only reports whether `OPENAI_API_KEY` is set. It never prints the
value.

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
cd packages/cli
python -m pytest -q
```

v0.1.0 ships with 14 tests; all 14 pass on the development machine
(`14 passed in 0.05s`, pytest 9.2.0, Python 3.12.3).

CI runs the same tests plus `ctk skills validate` on every push and pull
request (`.github/workflows/ci.yml`).

## Roadmap

- **v0.1.0 (this release):** CLI basics (`doctor`, `skills list`,
  `skills validate`), 3 high-quality Skills, basic tests.
- **v0.2.0:** Skill Test Lab — format checks, automated test runs,
  quality scores and diagnostic reports.
- **v0.3.0:** Community — open Issues and PRs, contribution guide,
  community-submitted Skills, GitHub Releases.
- **v0.4.0:** Ecosystem — more languages, optional MCP integration,
  plugin distribution, Skill quality leaderboard.

## Contributing

Contributions are welcome — even a single Skill counts. See
[CONTRIBUTING.md](CONTRIBUTING.md) and our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

MIT — see [LICENSE](LICENSE).
