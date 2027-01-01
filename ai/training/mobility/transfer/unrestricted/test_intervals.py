"""Check family error, discrete cutoffs and power under the planned alternatives."""

from __future__ import annotations

from math import comb, isclose

from ai.training.mobility.transfer.unrestricted.intervals import design, interval


def test_endpoints() -> None:
    """A sample with all identical outcomes has a closed-form interval."""
    root = (1 / 120) ** (1 / 2000)
    lower, upper = interval(2000, 0)
    if lower or not isclose(upper, 1 - root):
        raise AssertionError((lower, upper))
    lower, upper = interval(2000, 2000)
    if not isclose(lower, root) or upper != 1:
        raise AssertionError((lower, upper))


def test_power() -> None:
    """Cross-check a smaller design against direct binomial sums."""
    minimum, reject, maximum, support = design(100)
    expected = sum(comb(100, k) * 9 ** (100 - k) for k in range(12, 101)) / 10**100
    if (minimum, maximum) != (12, 0):
        raise AssertionError((minimum, maximum))
    if not isclose(reject, expected) or not isclose(support, 0.99**100):
        raise AssertionError((reject, support))
    if design(1) != (2, 0.0, -1, 0.0):
        raise AssertionError("Neither decision is possible on one draw")


def test_decisions() -> None:
    """Verify that moving one draw across either cutoff changes the decision."""
    for n, failures, nonpasses in [(1500, 97, 55), (2000, 125, 76)]:
        minimum, reject, maximum, support = design(n)
        if (minimum, maximum) != (failures, nonpasses) or min(reject, support) < 0.9:
            raise AssertionError((minimum, reject, maximum, support))
        if not interval(n, failures - 1)[0] <= 0.05 < interval(n, failures)[0]:
            raise AssertionError((n, failures))
        passes = n - nonpasses
        if not interval(n, passes - 1)[0] < 0.95 <= interval(n, passes)[0]:
            raise AssertionError((n, passes))


if __name__ == "__main__":
    test_endpoints()
    test_power()
    test_decisions()
