"""Use the actual likelihood of a later phrase with and without an earlier one."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.inference.experiments.behavior.failed.sequences.order import Span, discover

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.sequences.order import Order


@dataclass(frozen=True)
class Scores:
    """Cumulative log probabilities of each suffix in shared exact units."""

    rows: tuple[tuple[int, ...], ...]
    scale: int

    @classmethod
    def measured(cls, suffixes: list[list[float]]) -> Scores:
        """Represent the measured floating-point log probabilities exactly."""
        if not suffixes or any(
            len(row) != len(suffixes) - i for i, row in enumerate(suffixes)
        ):
            raise ValueError("Expected one log probability per word in every suffix")
        scale = max(value.as_integer_ratio()[1] for row in suffixes for value in row)
        rows = []
        for i, row in enumerate(suffixes):
            values = [0] * (i + 1)
            for value in row:
                num, den = value.as_integer_ratio()
                values.append(values[-1] + num * (scale // den))
            rows.append(tuple(values))
        return cls(tuple(rows), scale)

    def logp(self, start: int, target: Span) -> int:
        """Read the log probability of target given the words since start."""
        if not 0 <= start <= target.start < target.stop <= len(self.rows):
            raise ValueError("Expected the target to follow its conditioning prefix")
        return self.rows[start][target.stop] - self.rows[start][target.start]

    def gain(self, first: Span, second: Span) -> int:
        """Score both spans in their observed order, preserving every intervening word."""
        a, b = sorted((first, second))
        if not 0 <= a.start < a.stop <= b.start:
            raise ValueError("Expected two disjoint spans")
        return self.logp(a.start, b) - self.logp(a.stop, b)

    def strength(self, a: Span, b: Span) -> Fraction:
        """Report nats per pair of words in the two participants."""
        return Fraction(self.gain(a, b), self.scale * a.size() * b.size())


class Result(NamedTuple):
    """The observed order, query count and number of independently checked spans."""

    order: Order
    asked: int
    checked: int


@dataclass(frozen=True)
class Question:
    """Hold the two alternative spans fixed and vary the middle phrase."""

    scores: Scores
    left: Span
    right: Span

    @property
    def middle(self) -> Span:
        """Locate the text between the alternatives."""
        return Span(self.left.stop, self.right.start)

    def gap(self, x: Span) -> int:
        """Choose between direct measurements, multiplying out common denominators."""
        if not self.left.stop <= x.start < x.stop <= self.right.start:
            raise ValueError("The anchor must lie between the alternatives")
        return self.right.size() * self.scores.gain(
            self.left, x
        ) - self.left.size() * self.scores.gain(x, self.right)

    def ask(self, x: Span) -> int:
        """Return just the preferred alternative for one anchor."""
        value = self.gap(x)
        return (value > 0) - (value < 0)

    def level(self, cut: int) -> int:
        """Calculate a cut value by the separate boundary formula."""
        if not self.left.stop <= cut <= self.right.start:
            raise ValueError("Cut outside the middle")
        rows = self.scores.rows
        incoming = (
            rows[self.left.start][cut]
            - rows[self.left.start][self.left.stop]
            - rows[self.left.stop][cut]
        )
        remaining = self.scores.logp(cut, self.right)
        return self.right.size() * incoming + self.left.size() * remaining

    def verify(self) -> Result:
        """Discover an order from signs, then check every possible intervening span."""
        order, asked = discover(self.middle, self.ask)
        if len(list(order.premises())) != self.middle.size():
            raise AssertionError("Wrong number of retained comparisons")
        checked = 0
        for i, j in combinations(range(self.middle.start, self.middle.stop + 1), 2):
            phrase = Span(i, j)
            value = self.gap(phrase)
            if value != self.level(j) - self.level(i):
                raise AssertionError("The difference of cut values failed")
            if order.answer(phrase) != self.ask(phrase):
                raise AssertionError("A span decision changed")
            checked += 1
        return Result(order, asked, checked)
