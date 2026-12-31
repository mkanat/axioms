"""Align a proposed relation between X and Y in independent training rows."""

from __future__ import annotations

from collections import Counter
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.roles import WIDTH, occurrences

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.answers.discover import Example, Words
    from ai.training.answers.roles import Codes, Table
    from ai.training.completion.index import Index

type Gap = tuple[int, Codes]
type Slots = dict[Codes, Words]
REACH = 12


class Counts(NamedTuple):
    """One vote per row for each distinct kind of evidence."""

    together: int
    same: int
    flipped: int


class Witnesses(NamedTuple):
    """Evidence linking a given X to each possible Y."""

    origin: Words
    rows: int
    items: dict[Words, Counts]


def shorten(index: Index, words: Words) -> Words:
    """Use the longest interval with at least five witnesses, preferring rarer ones."""
    for size in range(len(words), 0, -1):
        best = ()
        rank = 0
        for i in range(len(words) - size + 1):
            block = words[i : i + size]
            codes = tuple(index.encode(block))
            frequency = (
                index.frequency(codes[0])
                if size == 1
                else sum(1 for _ in occurrences(index, codes))
            )
            if frequency >= 5 and (not rank or frequency < rank):
                best = block
                rank = frequency
        if best:
            return best
    return words


class Links:
    """Witnesses for candidate answers relative to a changing word or Collection."""

    def __init__(
        self,
        index: Index,
        table: Table,
        examples: Sequence[Example],
        excluded: set[int],
        *,
        punctuation: bool,
    ) -> None:
        """Align the original word pairs away from the question-and-answer rows."""
        self.index = index
        self.stop = {0}
        if punctuation:
            self.stop.update(index.encode([".", "!", "?"]))
        self.skip = excluded
        self.options: Slots = {
            codes: key
            for key in table.options
            if min(codes := tuple(index.encode(key))) > 0
        }
        samples = [set(self.gaps((item.echo,), (item.new,))) for item in examples]
        self.shared = set.intersection(*samples)

    def window(self, p: int, n: int) -> tuple[int, int]:
        """Limit to the current row and stop before crossing punctuation if set."""
        text = self.index.text
        start, end = p, p + n
        while start > p - REACH and text[start - 1] not in self.stop:
            start -= 1
        while end < p + n + REACH and text[end] not in self.stop:
            end += 1
        return start, end

    def _spans(self, p: int, n: int, slots: Slots) -> Iterator[tuple[Words, Gap]]:
        """Try any permitted Collection wholly on one side of the origin."""
        text = self.index.text
        start, end = self.window(p, n)
        for a, b, sign in ((start, p, -1), (p + n, end, 1)):
            for i in range(a, b):
                key = ()
                for j in range(i, min(i + WIDTH, b)):
                    key = (*key, text[j])
                    if key in slots:
                        between = text[j + 1 : p] if sign < 0 else text[p + n : i]
                        yield slots[key], (sign, tuple(between))

    def gaps(self, x: Words, y: Words) -> Iterator[Gap]:
        """Return signed intervals between the two origins."""
        codes = tuple(self.index.encode(x))
        slots = {tuple(self.index.encode(y)): y}
        for p in occurrences(self.index, codes):
            if p not in self.skip:
                for _, gap in self._spans(p, len(x), slots):
                    yield gap

    def observe(self, x: Words) -> Witnesses:
        """Count row support for each Y, for both signs and for the reverse alone."""
        positions = sorted(
            p
            for p in occurrences(self.index, tuple(self.index.encode(x)))
            if p not in self.skip
        )
        rows = 0
        counts: Counter[Words] = Counter()
        same: Counter[Words] = Counter()
        flipped: Counter[Words] = Counter()
        folded = tuple(w.casefold() for w in x)
        for _, group in groupby(positions, key=self.index.row):
            rows += 1
            items = {
                item for p in group for item in self._spans(p, len(x), self.options)
            }
            counts.update({w for w, _ in items if w != folded})
            same.update({w for w, g in items if g in self.shared})
            flipped.update({w for w, (d, g) in items if (-d, g) in self.shared})
        return Witnesses(
            x,
            rows,
            {w: Counts(c, same[w], flipped[w]) for w, c in counts.items()},
        )
