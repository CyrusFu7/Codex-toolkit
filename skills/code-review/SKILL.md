---
name: code-review
description: Review a code diff or pull request for bugs, security issues, and style problems, and report findings with file and line references.
---

# Code Review

Use this skill when the user asks for a code review, or when a pull request
needs a second pair of eyes before merging.

## Workflow

1. **Get the change.** Read the diff (`git diff`, `git diff HEAD~1`, or the
   PR diff). Never review code you have not actually read.
2. **Understand intent first.** Read the surrounding code and any linked
   issue or PR description before judging a line.
3. **Check in this order:**
   - Correctness: logic errors, off-by-one, wrong conditions, missing
     edge cases (empty input, null, errors from I/O).
   - Security: injection, secrets in code, unsafe deserialization,
     missing auth checks, path traversal.
   - Resources: unclosed files/connections, unbounded loops or growth.
   - Style and readability: only flag what hurts understanding; do not
     nitpick personal taste.
4. **Verify before claiming.** If you suspect a bug, trace the code path
   or run the relevant test. Do not report a bug you have not confirmed.
5. **Report.** Group findings by severity (blocker / should-fix / nit),
   each with file, line, what is wrong, and a suggested fix. End with
   one short verdict: approve, approve with nits, or needs changes.

## Scope limits

- This skill reviews code; it does not fix the code for you. If the user
  wants fixes, ask (or run the fix as a separate task).
- It cannot run code the user has not given you access to, and it cannot
  review a PR on a host it cannot reach.
- Do not invent line numbers. Quote the exact lines you actually read.
