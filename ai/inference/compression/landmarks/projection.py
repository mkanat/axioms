"""Measure a position along two named references using only Similarity answers."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

type Point = Sequence[int | Fraction]


class Mark(NamedTuple):
    """Contributions of X and the left and right references to a participant."""

    x: Fraction
    left: Fraction
    right: Fraction

    def join(self, other: Mark) -> Mark:
        """Form the Collection of two distinct participants."""
        if self == other:
            raise ValueError("The same participant cannot appear twice")
        return Mark(
            (self.x + other.x) / 2,
            (self.left + other.left) / 2,
            (self.right + other.right) / 2,
        )


_ZERO, _ONE = Fraction(0), Fraction(1)
_HALF = Fraction(1, 2)
LEFT = Mark(_ZERO, _ONE, _ZERO)
RIGHT = Mark(_ZERO, _ZERO, _ONE)
TARGET = Mark(_ONE, _ZERO, _ZERO)


class Interval(NamedTuple):
    """An open interval or, when the bounds coincide, one exact position."""

    low: Fraction
    high: Fraction

    def join(self, other: Interval) -> Interval:
        """Propagate the position bounds to the mark of a Collection."""
        return Interval((self.low + other.low) / 2, (self.high + other.high) / 2)

    def choice(self) -> int | None:
        """Return -1 for left, 1 for right, 0 for equality, None if still open."""
        if self.low == self.high == _HALF:
            return 0
        if self.high <= _HALF:
            return -1
        if self.low >= _HALF:
            return 1
        return None


def locate(
    ask: Callable[[Mark, Mark, Mark], int], *, bits: int = 12, max_expansions: int = 64
) -> Interval:
    """Infer a position using comparison signs alone. No coordinates are supplied."""
    if bits < 0:
        raise ValueError("Precision must be nonnegative")
    anchor = TARGET
    scale = 1
    center = LEFT.join(RIGHT)

    def original(t: Fraction) -> Fraction:
        return _HALF + scale * (t - _HALF)

    # Sharing half the anchor with the right reference tests t against
    # zero. Sharing with the left tests it against one. If necessary, bring
    # the point closer to the midpoint until its projection is in range.
    for _ in range(max_expansions + 1):
        low = ask(anchor.join(RIGHT), LEFT, RIGHT)
        high = ask(anchor.join(LEFT), LEFT, RIGHT)
        if (low, high) not in {(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)}:
            raise ValueError("Inconsistent endpoint answers")
        if low == 0 or high == 0:
            t = original(_ZERO if low == 0 else _ONE)
            return Interval(t, t)
        if low == 1 and high == -1:
            break
        anchor = anchor.join(center)
        scale *= 2
    else:
        raise ValueError("Could not bracket the projection within the search budget")

    a, b = LEFT, RIGHT
    for _ in range(bits + scale.bit_length() - 1):
        result = ask(anchor, a, b)
        midpoint = a.join(b)
        if result == 0:
            t = original(midpoint.right)
            return Interval(t, t)
        if result == -1:
            b = midpoint
        elif result == 1:
            a = midpoint
        else:
            raise ValueError("Invalid comparison")
    return Interval(original(a.right), original(b.right))


def squared(a: Point, b: Point) -> Fraction:
    """Calculate a squared distance without rounding."""
    return Fraction(sum((p - q) ** 2 for p, q in zip(a, b, strict=True)))


class Observer:
    """Answer the permitted questions by measuring the marks in an exact drawing."""

    def __init__(self, x: Point, left: Point, right: Point) -> None:
        """Keep just the three squared distances for the simulated observer."""
        self.distances = (squared(x, left), squared(x, right), squared(left, right))
        if min(self.distances) == 0:
            raise ValueError("Expected three distinct points")
        self.questions = 0

    def _distance(self, a: Mark, b: Mark) -> Fraction:
        # The difference coefficients sum to zero. Expanding the square
        # cancels the unknown squared norms of the three starting points.
        delta = [p - q for p, q in zip(a, b, strict=True)]
        return -sum(
            (
                u * v * d
                for (u, v), d in zip(
                    combinations(delta, 2), self.distances, strict=True
                )
            ),
            _ZERO,
        )

    def ask(self, x: Mark, left: Mark, right: Mark) -> int:
        """Report only which mark is nearer. Check Participation for these queries."""
        if min(x.x, left.left, right.right) <= 0 or left.x or right.x or left == right:
            raise ValueError("Expected distinct representatives X, left and right")
        self.questions += 1
        gap = self._distance(x, left) - self._distance(x, right)
        return (gap > 0) - (gap < 0)

    def exact(self) -> Fraction:
        """Use the distances directly as a verification control after inference."""
        a, b, d = self.distances
        return (a - b + d) / (2 * d)
