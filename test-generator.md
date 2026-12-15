# Test case: test-generator

## Input

Generate tests for this function:

```python
def divide(a, b):
    return a / b
```

## Expected behavior

Good generated tests must cover, at minimum:

1. Happy path: `divide(6, 3) == 2`.
2. Edge cases: `divide(5, 2) == 2.5`, `divide(0, 5) == 0`.
3. Failure mode: `divide(1, 0)` raises `ZeroDivisionError`
   (assert the error, do not let the test crash).

The tests must be runnable, independent of each other, and the report
must show the real result of running them — never a made-up number.
