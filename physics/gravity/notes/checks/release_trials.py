"""Replay the uncalibrated tests in two_changes.md with exact arithmetic.

The generator knows the Rule and the initial distance in clock gaps. The
classifier gets two observed ratios, the age of the oldest record, and a way
to request one more preparation in multiples of the original separation.
"""

from __future__ import annotations

from collections import Counter
from enum import Enum, auto
from fractions import Fraction
from functools import cache
from math import ceil
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable


class Rule(Enum):
    """Candidates left after the first step excludes screening."""

    INVERSE = auto()
    PRESENT = auto()
    RECORDED = auto()
    SHARES = auto()
    MOTION_FIRST = auto()
    GAPS = auto()
    REFINEMENT = auto()


@cache
def estimate(r: Fraction, age: int) -> Fraction:
    """Estimate the fraction for a record of the given age."""
    if age < 0:
        return Fraction(0)
    subdivisions = 2**age
    q = Fraction(max(2, ceil(subdivisions * r)), subdivisions)
    return 1 / (q * (1 + q * q))


def pull(rule: Rule, history: list[Fraction]) -> Fraction:
    """Compute a change of step from all the recorded separations."""
    old, r = history[-2:]
    if rule is Rule.INVERSE:
        return 1 / (r * r)
    if rule in {Rule.PRESENT, Rule.RECORDED}:
        distance = r if rule is Rule.PRESENT else old
        return 1 / (1 + distance * distance)
    if rule is Rule.GAPS:
        return r / ceil(r) ** 3
    if rule is Rule.SHARES:
        return r * estimate(r, 0)
    if rule is Rule.MOTION_FIRST:
        return (2 * r - old) * estimate(r, 0)
    # Calculate every correction, including zero ones, as a cross-check
    # on the cancellation used in the proof.
    result = Fraction(0)
    for age, past in enumerate(reversed(history)):
        result += estimate(past, age) - estimate(past, age - 1)
    return r * result


def first_match(test: Callable[[int], bool]) -> int:
    """Find the first positive integer passing a monotone test."""
    low, high = 0, 1
    while not test(high):
        high *= 2
    while high - low > 1:
        mid = (low + high) // 2
        if test(mid):
            high = mid
        else:
            low = mid
    return high


def identify(
    fraction: Fraction,
    ratio: Fraction,
    age: int,
    repeat: Callable[[Fraction, Fraction], Fraction],
) -> Rule:
    """Identify a promised candidate for a qualifying fall."""
    parts = 2**age
    m = first_match(lambda j: fraction * (j**3 + parts * parts * j) >= parts**3)
    matched = fraction * (m**3 + parts * parts * m) == parts**3
    if matched:
        # Change only the oldest position.
        revised = repeat(Fraction(m - 1, m), Fraction(1))
        if revised != fraction:
            expected = m + 1 if m % 2 else m - 1
            if revised * (expected**3 + parts * parts * expected) != parts**3:
                raise ValueError("Unexpected response to the older position")
            return Rule.REFINEMENT

    if ratio == 1:
        return Rule.RECORDED
    d = first_match(lambda j: j * fraction >= 1)
    if not matched and d * fraction != 1:
        # Only the two smooth responses remain. Double every separation.
        doubled = repeat(Fraction(2), Fraction(2))
        return Rule.INVERSE if 4 * doubled == fraction else Rule.PRESENT

    return identify_rational(fraction, ratio, d)


def identify_rational(fraction: Fraction, ratio: Fraction, d: int) -> Rule:
    """Use the rational t supplied by a successful integer comparison."""
    t = 1 - 2 * fraction
    if ratio * t * t == 1:
        return Rule.INVERSE
    if ratio > 1 and ratio * t * t < 1:
        return Rule.PRESENT
    n = first_match(lambda j: j**3 + j >= d)
    if d * fraction == 1:
        if n**3 == d and ratio in {t, Fraction(d - 2, (n - 1) ** 3)}:
            return Rule.GAPS
        if n**3 + n == d:
            count = n - 1 if ratio > 1 else n
            e = count**3 + count
            if ratio * e == d - 2:
                return Rule.SHARES
            if ratio * e == d - 4:
                return Rule.MOTION_FIRST
    raise ValueError("No finite candidate matches the two readings")


def check(rule: Rule, r: Fraction, age: int) -> str | None:
    """Replay one free fall. Allow a single follow-up preparation."""
    history = [r] * (age + 1)
    a = pull(rule, history)
    if a * 8 > r:
        return None
    history.append(r - 2 * a)
    b = pull(rule, history)
    if a <= 0 or b <= 0 or r == 4 * a + 2 * b:
        raise ValueError("Invalid or coincident destinations")
    mode = "one release"

    def repeat(oldest: Fraction, rest: Fraction) -> Fraction:
        nonlocal mode
        if mode != "one release":
            raise ValueError("More than two preparations requested")
        mode = "changed oldest" if rest == 1 else "doubled distance"
        other = pull(rule, [oldest * r] + [rest * r] * age)
        if 2 * other >= rest * r:
            raise ValueError("Second release failed to keep the order")
        return other / r

    actual = identify(a / r, b / a, age, repeat)
    if actual is not rule:
        raise ValueError(f"At {r} gaps and age {age}, got {actual} for {rule}")
    return mode


def separations() -> list[Fraction]:
    """Sample exact boundaries and both sides of a change of count."""
    values = {Fraction(i, j) for j in range(1, 19) for i in range(j, 55 * j)}
    near = Fraction(1, 10**8)
    for n in range(1, 65):
        values.update((n - near, n + near))
    for n in range(2, 39):
        for d in (n**3, n**3 + n):
            boundary = Fraction((n - 1) * d, d - 2)
            values.update((boundary - near, boundary, boundary + near))
    values.update(2**i + Fraction(1, 17) for i in range(6, 67, 10))
    return sorted(values)


def main() -> None:
    """Check every candidate against the same set of initial separations."""
    distances = separations()
    counts: Counter[str] = Counter()
    for rule in Rule:
        for r in distances:
            for age in range(2, 14):
                mode = check(rule, r, age)
                if mode is not None:
                    counts[mode] += 1
    print(len(distances), "separations,", counts.total(), "qualifying releases")
    for mode, count in counts.items():
        print(mode, count)


if __name__ == "__main__":
    main()
