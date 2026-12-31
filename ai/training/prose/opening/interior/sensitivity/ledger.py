"""Read original evidence and variable-length choice tables in visible order."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.ledger import decisions, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.interior.sensitivity.run import Paths
    from ai.training.prose.opening.ledger import Decision, Tokens

ARMS = (1, 2, 3, 16)


class Track(NamedTuple):
    """Index candidates and edits from zero, using absolute paragraph positions."""

    number: int
    frame: int
    start: int
    n: int
    proposals: int
    leaders: int
    original: Tokens
    words: memoryview[int]
    edits: memoryview[int]

    def candidate(self, index: int) -> Tokens:
        """Read all six positions including End and padding."""
        if not 0 <= index < self.proposals:
            raise IndexError(index)
        return tuple(self.words[6 * index : 6 * index + 6])

    def edit(self, at: int) -> tuple[int, Tokens]:
        """Return evidence changes and winning local candidate numbers."""
        if not self.start <= at < self.start + self.n:
            raise IndexError(at)
        offset = 5 * (at - self.start)
        return self.edits[offset], tuple(self.edits[offset + 1 : offset + 5])


def tracks(path: Path) -> Iterator[Track]:
    """Map the binary sequence without collecting all candidate continuations."""
    raw = numbers(path)
    i = 0
    while i < len(raw):
        q, frame, start, n, c, k = raw[i : i + 6]
        labels = tuple(raw[i + 6 : i + 10])
        begin = i + 10
        middle = begin + 6 * c
        end = middle + 5 * n
        if not 2 <= k <= c or max(labels) >= k or end > len(raw):
            raise ValueError((q, "Invalid trial layout"))
        yield Track(
            q, frame, start, n, c, k, labels, raw[begin:middle], raw[middle:end]
        )
        i = end


class Case(NamedTuple):
    """Keep the earlier proposal, its supporters and every intervention together."""

    decision: Decision
    ballot: Ballot
    track: Track
    sites: memoryview[int]


def cases(p: Paths, split: str) -> Iterator[Case]:
    """Join all four ledgers and check that the protected intervals remain intact."""
    pool = numbers(p.opening / f"{split}.ties")
    trials = tracks(p.output / f"{split}.tracks")
    prior = ballots(p.earlier / f"{split}.ballots")
    old = decisions(p.opening / f"{split}.votes")
    d = next(old, None)
    i = 0
    for b, t in zip(prior, trials, strict=True):
        while d and d.number < b.number:
            d = next(old, None)
        while i < len(pool) and pool[i] < b.number:
            i += pool[i + 1] + 2
        if not d or d.number != b.number or pool[i] != t.number or t.number != b.number:
            raise ValueError((b.number, "Missing request"))
        count = pool[i + 1]
        cut = b.cut - b.z
        start = min(cut, max(5, b.width + b.a))
        if (
            (t.frame, t.start, t.n) != (d.frame, start, cut - start)
            or count != d.retained.sites
            or not d.move.tie
            or t.leaders * b.top != b.n
            or i + count + 2 > len(pool)
        ):
            raise ValueError((b.number, "Different candidates or positions"))
        yield Case(d, b, t, pool[i + 2 : i + count + 2])
        i += count + 2
