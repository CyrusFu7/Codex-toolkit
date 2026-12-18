# Contributing to Codex Toolkit

Thanks for helping! This project is maintained by a student and a friendly
AI, so keep it welcoming and simple.

## How to contribute

1. Fork the repository and create a branch from `main`.
2. Make your change. Keep it small — one skill, one fix, or one docs
   improvement per pull request.
3. Run the checks before opening a PR:

   ```bash
   # From the repository root in an activated virtual environment
   python -m pip install -e 'packages/cli[dev]'
   python -m pytest packages/cli/tests -q
   ctk skills validate --skills-dir skills --strict
   ctk lab check --root .
   ```

   All checks must pass.
4. Open a pull request and describe what changed and why.

## Adding a Skill

- Create `skills/<your-skill-name>/SKILL.md` (lowercase, hyphens).
- Frontmatter must have `name` (same as the directory) and a short
  `description` (under 200 characters).
- Include a `Workflow` section with concrete steps, and a `Scope limits`
  section saying what the skill does **not** do.
- Add a test case in `skill-tests/cases/<your-skill-name>.md`: one sample
  input under `## Input` and the rubric under `## Expected behavior`.
- Run `ctk skills validate` — your skill must pass.

## Code style

- Python 3.9+, standard library plus PyYAML for the CLI.
- Write clear names and short comments in English; add a brief Chinese
  comment where a step is non-obvious.
- Never commit secrets, API keys, or tokens. `ctk doctor` only reports
  whether `OPENAI_API_KEY` is set — it never prints its value.

## Code of Conduct

Be kind and respectful. See `CODE_OF_CONDUCT.md`.
