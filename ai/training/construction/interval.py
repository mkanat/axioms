"""Generate a row by aligning two endpoints and exchanging the interval."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.construction.engine import clean, improves
from ai.training.corpus.prepare import number

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.construction.engine import Evidence, Row, Score


class Interval(NamedTuple):
    """Positions of the left and right endpoints in the original row."""

    row: Row
    i: int
    j: int

    @property
    def inside(self) -> Row:
        """Symbols strictly between the endpoints."""
        return self.row[self.i + 1 : self.j]


class Transfer(NamedTuple):
    """A proposal to retain the outside of one row and insert from another."""

    frame: Interval
    donor: Interval
    words: Row

    @property
    def text(self) -> str:
        """The new sentence, including the original terminator."""
        return " ".join(self.words) + self.frame.row[-1]


def exterior(frame: Interval, donor: Interval) -> int:
    """Count additional exact Masses aligned outside the fixed endpoints."""

    def neighbors(interval: Interval) -> tuple[Row, Row]:
        row, i, j = interval
        return (("<Start>", *row[:i]))[::-1][:3], row[j + 1 : j + 4]

    return sum(
        x == y
        for a, b in zip(neighbors(frame), neighbors(donor), strict=True)
        for x, y in zip(a, b, strict=False)
    )


def interior(evidence: Evidence, pick: Transfer) -> tuple[float, float]:
    """Agreement by Mass and by Mobility, looking from both endpoints."""
    left, right = pick.frame.inside, pick.donor.inside
    views = ((left, right), (left[::-1], right[::-1]))
    return (
        sum(evidence.agreement(v, exact=True) for v in views) / 2,
        sum(evidence.agreement(v, exact=False) for v in views) / 2,
    )


class Intervals:
    """Allowed inserted Collections, grouped by both endpoint Masses."""

    def __init__(self, evidence: Evidence):
        """Enumerate bounded intervals in possible whole frames."""
        self.evidence = evidence
        self.frames: dict[tuple[str, str], list[Interval]] = defaultdict(list)
        for row in evidence.sources:
            if 6 <= len(row) <= 17 and clean(row):
                for i in range(len(row) - 2):
                    for j in range(i + 2, min(i + 8, len(row) - 1)):
                        self.frames[(row[i], row[j])].append(Interval(row, i, j))

    def _donors(self, word: str) -> Iterator[Interval]:
        for row, index in self.evidence.positions[word]:
            for i in range(max(0, index - 6), index):
                for j in range(index + 1, min(i + 8, len(row))):
                    if all(m.isalpha() for m in row[i : j + 1]):
                        yield Interval(row, i, j)

    def _transfers(self, word: str, other: str | None) -> Iterator[Transfer]:
        for donor in self._donors(word):
            a, b = donor.row[donor.i], donor.row[donor.j]
            middle = donor.inside
            if len(middle) < 2 or len(middle) != len(set(middle)):
                continue
            for frame in self.frames.get((a, b), []):
                row = frame.row
                if word in row or (other and other not in row):
                    continue
                words = row[: frame.i + 1] + middle + row[frame.j : -1]
                if (
                    len(words) > 15
                    or len(words) != len(set(words))
                    or 4 * (len(middle) + 2) > 3 * len(words)
                    or len(set(middle) - set(frame.inside)) < 2
                ):
                    continue
                if other and other not in row[: frame.i + 1] + row[frame.j : -1]:
                    continue
                yield Transfer(frame, donor, words)

    def choices(
        self, request: Row, ties: set[str] | None = None
    ) -> dict[str, Transfer]:
        """Change which side of each endpoint supplies the first comparison."""
        best: dict[str, Score] = {}
        if ties is None:
            ties = set()
        picks: dict[str, Transfer] = {}
        for word in sorted(request):
            other = next((w for w in request if w != word), None)
            for pick in self._transfers(word, other):
                mass, mobility = interior(self.evidence, pick)
                outer = exterior(pick.frame, pick.donor)
                tie = number(pick.text)
                for method, score in (
                    ("inside", (mass, outer, tie)),
                    ("transfer", (mobility, outer, tie)),
                    ("outside", (outer, mobility, tie)),
                ):
                    if (
                        (method not in best or score[:2] >= best[method][:2])
                        and self.evidence.fresh(pick.words)
                        and improves(best, method, score, ties)
                    ):
                        picks[method] = pick
        return picks
