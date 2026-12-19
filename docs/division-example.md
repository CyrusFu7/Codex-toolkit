# Which test catches the extra slash?

A function should return the full quotient. A change from `/` to `//` slips past the test for `6 / 3` because both operators produce a value equal to 2.

## Try the skill

Open the repository in Codex and paste this request. The [Test Generator workflow](../skills/test-generator/SKILL.md) and its [sample case](../skill-tests/cases/test-generator.md) are included in the checkout.

> Follow skills/test-generator/SKILL.md. In a fresh temporary directory, write a Python function divide(a, b) that returns a / b. Write four independent pytest tests for exact division, a fractional quotient, a zero numerator and division by zero. Run them. In the temporary copy only, change / to // and rerun. Which test fails and why? Show the actual output.

## Reproduce locally

Save the following as `test_divide.py` in an empty directory with pytest installed. Run `python -m pytest -q`, change the operator in the function to `//`, and run the same command again.

```python
import pytest


def divide(a, b):
    return a / b


def test_exact_division():
    assert divide(6, 3) == 2


def test_fractional_result():
    assert divide(5, 2) == 2.5


def test_zero_numerator():
    assert divide(0, 5) == 0


def test_zero_denominator():
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)
```

| Operator | Result | What changed |
| --- | --- | --- |
| `/` | 4 passed | 5 divided by 2 returns 2.5. |
| `//` | 1 failed, 3 passed | Floor division returns 2. Only `test_fractional_result` catches it. |

## Try the other two skills

- [Bug Investigator](../skills/bug-investigator/SKILL.md) — Give Codex the failing assertion and the function. Ask it to reproduce the failure and isolate the smallest fix.
- [Code Review](../skills/code-review/SKILL.md) — Give Codex the one-line diff. Ask which inputs change behavior and which test proves it.

[Try the free skill pack on Agensi](https://www.agensi.io/skills/codex-toolkit-for-code-review-debugging-and-tests) · [Back to the toolkit](../README.md)
