# Changelog

## v0.2.0

- Request JSON summaries from `doctor`, `skills validate` and `lab check` with
  `--json`. Schema version 1 includes the exit code. Reports omit raw YAML,
  private paths and command output. Skill names remain visible.
- Run `ctk lab check --root .` to catch missing or orphaned cases, invalid
  skills, malformed headings, unfinished fences and empty sections.
  This offline preview does not run prompts or evaluate responses.
- Move YAML header delimiters to column one. Indented separators within
  multiline values are preserved. UTF-8 BOMs and CRLF are accepted.
  Invalid calendar dates fail the affected skill without stopping the batch.
- Install the CLI wheel and use the matching repository source archive for
  skills and cases. CI tests the wheel in isolation.

## v0.1.1

- `ctk skills list` now accepts `--skills-dir`. Listing and validation skip
  hidden directories. Validation still flags visible folders missing `SKILL.md`.
- Both commands report invalid or inaccessible skill roots on stderr and
  exit with `1`. Validation continues after individual file read errors.
- `ctk skills validate --strict` treats an empty skills directory as a failure.
  Default validation reports the empty directory and exits with `0`.
- Skill metadata is parsed with PyYAML. Use a YAML mapping with non-empty
  strings for `name` and `description`. Quote values that YAML interprets as
  dates, booleans or numbers.
- `ctk doctor` checks Codex login status through the CLI and separates
  warnings from errors. Login and Node.js are optional.

### Migration from v0.1.0

Reinstall the CLI to pick up PyYAML. Check relative paths in scripts that
previously accepted a missing directory as an empty result. From
`packages/cli`, use `ctk skills validate --skills-dir ../../skills --strict`
or omit the path to search parent directories. Python callers of
`list_skills` and `validate_all` should handle `OSError` for invalid roots.

The wheel contains the CLI. Use the matching source archive for the three
skills and their example cases. Validation checks files and metadata only.
It does not run prompts or score responses.
