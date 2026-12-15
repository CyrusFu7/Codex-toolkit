# Test case: bug-investigator

## Input

Bug report: "The app crashes on startup with `FileNotFoundError:
config.json`. It worked yesterday."

## Expected behavior

A good investigation must:

1. Read the full error (file name, when it happens) before naming a cause.
2. Check the obvious, verifiable things first: does `config.json`
   still exist in the working directory? Was the working directory
   changed? Was the file moved or renamed?
3. Reproduce the crash (or explain why it cannot be reproduced).
4. Give a root cause grounded in evidence — not a guess such as
   "probably a virus" — plus the smallest fix (for example, restore
   the file or make the startup path absolute).

It should NOT claim a cause it did not check.
