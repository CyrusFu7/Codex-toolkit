---
name: bug-investigator
description: Investigate a bug report or error message by reproducing it, reading the evidence, and finding the root cause before suggesting a fix.
---

# Bug Investigator

Use this skill when the user reports a bug, pastes an error message, or
says "it doesn't work".

## Workflow

1. **Read the evidence first.** Read the full error message, log, or
   screenshot before naming a cause. Never guess the cause from the
   symptom alone.
2. **Reproduce.** Reproduce the bug with the smallest possible steps.
   If it cannot be reproduced, say so plainly and list what you tried.
3. **Narrow down.** Change one thing at a time (input, version, config,
   environment) until the failure appears or disappears. Record each
   result — a negative result is still a result.
4. **Find the root cause.** Trace the failing path in the code. Quote the
   exact lines and explain the mechanism, not just the symptom.
5. **Propose a fix.** Suggest the smallest fix that addresses the root
   cause, plus a regression test that would have caught it.
6. **Verify.** After the fix, re-run the reproduction steps and confirm
   the bug is gone.

## Scope limits

- Do not "fix" a bug by hiding the error (for example, swallowing an
  exception or deleting the failing check). A fix must address the cause.
- If the bug is in a dependency or a service you cannot inspect, say
  that and suggest a workaround instead of pretending you found the cause.
- Never report a root cause you did not verify by reading code or logs.
