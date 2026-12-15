---
name: test-generator
description: Generate focused tests for a function or module, covering the happy path, edge cases, and failure modes, and run them to confirm they pass.
---

# Test Generator

Use this skill when the user asks for tests, or when new code has no test
coverage.

## Workflow

1. **Read the code under test.** Understand what the function is supposed
   to do, including its inputs, outputs, and error cases.
2. **Plan cases before writing:**
   - Happy path: normal input, expected output.
   - Edge cases: empty input, zero, boundary values, very large input.
   - Failure modes: invalid input, missing files, network errors —
     the test should assert the error, not crash.
3. **Write small, independent tests.** One behavior per test, clear
   names, no shared mutable state between tests. Prefer the project's
   existing test framework and style.
4. **Run the tests.** Run the full suite (not just the new tests) and
   confirm everything passes. A new test that fails on correct code is
   a bad test — fix the test, not the code.
5. **Report.** List the cases added, what each covers, and the final
   test result (for example, "14 passed").

## Scope limits

- Tests check behavior, not implementation details. Do not assert on
  private internals that may change.
- 100% coverage is not the goal. Cover the behavior that matters and
  the mistakes that are likely.
- Never fabricate test results. Report the real output of the test run.
