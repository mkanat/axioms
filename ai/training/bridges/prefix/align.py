"""Extend an unseen pair without losing the exact positions of the earlier words."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT
from ai.training.bridges.prefix.columns import largest
from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.bridges.prefix.columns import Column

type Tail = tuple[int, ...]


def same_positions(text: memoryview[int], pos: int, prior: Tail) -> bool:
    """Compare known consecutive positions ending two steps before pos."""
    return all(text[pos - i] == w for i, w in enumerate(reversed(prior), 2))


def combined(original: Column, raw: int, extra: Column) -> int:
    """Count a direct witness once on its own and once per corroborating witness."""
    return max(
        {raw} | (original.keys() & extra.keys()),
        key=lambda w: (original[w] * (1 + extra[w]), original[w], -w),
    )


class Step(NamedTuple):
    """A direct alignment, a longer one with a hole, and their evidence."""

    plain: Column
    last: int
    earlier: Column
    first: int
    length: int

    def extended(self, donors: Column) -> int:
        """Use the two observations at exactly the same earlier positions."""
        return combined(self.earlier, self.first, donors)

    def keep(self) -> int:
        """Keep the shorter choice if any matching longer row permits it."""
        return self.last if self.last in self.earlier else self.first


class Archive:
    """Keep the actual paragraph and book boundaries in the initial books."""

    def __init__(self, table: Index, starts: list[int]) -> None:
        """Associate book starts with the exact prefix of the training index."""
        if starts[0] != 2 or starts[-1] != len(table.text):
            raise ValueError("Inconsistent book limits")
        self.table = table
        self.starts = starts

    @classmethod
    def open(cls) -> Archive:
        """Read only the part known as B."""
        starts = [
            int(s) for s in (OUT / "b.starts").read_text(encoding="utf-8").split()
        ]
        return cls(Index(HERE), starts)

    def book(self, pos: int) -> int:
        """Return a zero-based training book number."""
        return bisect_right(self.starts, pos) - 1

    def repeated(self, matches: Sequence[int], ahead: int) -> bool:
        """Require the same next spelling in at least two different books."""
        earlier: dict[int, int] = {}
        t = self.table.text
        for pos in matches:
            i = self.book(pos)
            if earlier.setdefault(t[pos + ahead], i) != i:
                return True
        return False

    def after(self, positions: Iterable[int], ahead: int) -> Column:
        """Count the Masses or End immediately following the complete Collection."""
        text = self.table.text
        return Counter(text[p + ahead] for p in positions)

    def borrowed(self, u: int, y: int, tail: Tail, prior: Tail) -> Column:
        """Align on u, substitute y for the final x, require all other matches."""
        t = self.table
        positions = t.witnesses((u, y), 2)
        return self.after(
            (
                p
                for p in positions
                if (not prior or same_positions(t.text, p, prior))
                and all(t.text[p + i] == w for i, w in enumerate(tail, 1))
            ),
            len(tail) + 1,
        )


class Origin:
    """Retain all rows for one final x while extending the prefix."""

    def __init__(self, archive: Archive, x: int) -> None:
        """Order occurrences by an earlier origin to allow a hole at -1."""
        self.archive = archive
        self.x = x
        t = archive.table.text
        self.posts = archive.table.witnesses((x,), 1)
        self.before: dict[int, list[int]] = defaultdict(list)
        for p in self.posts:
            if t[p - 1] and t[p - 2]:
                self.before[t[p - 2]].append(p)
        self.continue_from = lru_cache(maxsize=256)(self._continue)
        self.unbroken = lru_cache(maxsize=256)(self._unbroken)
        self.gap = lru_cache(maxsize=1024)(self._gap)
        self.extend = lru_cache(maxsize=8192)(self._extend)

    def close(self) -> None:
        """Release the largest collections after the last prompt for this x."""
        self.before.clear()
        self.continue_from.cache_clear()
        self.unbroken.cache_clear()
        self.gap.cache_clear()
        self.extend.cache_clear()

    def _continue(self, tail: Tail) -> Sequence[int]:
        """Retain an entire continuation after x at each step."""
        if not tail:
            return self.posts
        t = self.archive.table
        if len(tail) <= 2:
            return [p - len(tail) for p in t.witnesses((self.x, *tail), len(tail) + 1)]
        return [
            p
            for p in self.continue_from(tail[:-1])
            if t.text[p + len(tail)] == tail[-1]
        ]

    def _unbroken(self, tail: Tail) -> tuple[Column, int]:
        """Count the column after the Collection beginning at x."""
        raw = self.archive.after(self.continue_from(tail), len(tail) + 1)
        return raw, largest(raw)

    def _gap(self, earlier: int, tail: Tail) -> Sequence[int]:
        """Lookup positions r, unknown, x and the entire proposed tail in one row."""
        first = self.before.get(earlier, [])
        if not first or not tail:
            return first
        t = self.archive.table.text
        suffix = self.continue_from(tail)
        left = self.gap(earlier, tail[:-1])
        if len(suffix) < len(left):
            return [p for p in suffix if t[p - 1] and t[p - 2] == earlier]
        return [p for p in left if t[p + len(tail)] == tail[-1]]

    def _extend(self, earlier: Tail, tail: Tail) -> Step:
        """Grow a contiguous Collection leftwards on the other side of a hole."""
        raw, first = self.unbroken(tail)
        matches = self.gap(earlier[-1], tail) if earlier else None
        back = 0
        inputs = self.archive.table.text
        if matches and self.archive.repeated(matches, len(tail) + 1):
            back = 1
        while back and back < len(earlier) and matches:
            longer = [p for p in matches if inputs[p - 2 - back] == earlier[-1 - back]]
            if not self.archive.repeated(longer, len(tail) + 1):
                break
            matches = longer
            back += 1
        if not back or not matches:
            return Step(raw, first, raw, first, 0)
        counted = self.archive.after(matches, len(tail) + 1)
        return Step(raw, first, counted, largest(counted), back)

    def grow(
        self, prompt: Tail, donors: tuple[int, ...], mode: str, limit: int
    ) -> Iterator[int]:
        """Write by taking the whole result so far as a new Collection."""
        if prompt[-1] != self.x or len(prompt) < 2:
            raise ValueError("Prompt and origin disagree")
        words: Tail = ()
        for _ in range(limit):
            step = self.extend(prompt[:-2], words)
            z = self.select(step, prompt, donors, words, mode)
            yield z
            if not z:
                return
            words = (*words, z)

    def select(
        self, step: Step, prompt: Tail, donors: tuple[int, ...], tail: Tail, mode: str
    ) -> int:
        """Choose the next symbol without access to later positions."""
        if mode == "last":
            return step.last
        if mode == "earlier":
            return step.first
        if mode == "keep":
            return step.keep()
        if mode not in {"boost", "align", "concur"}:
            raise ValueError("Unknown method")
        prior = () if mode == "boost" else prompt[-2 - step.length : -2]
        extra: Column = Counter()
        for y in donors:
            extra.update(self.archive.borrowed(prompt[-2], y, tail, prior))
        if mode == "boost":
            return combined(step.plain, step.last, extra)
        if mode == "align":
            return step.extended(extra)
        return max(
            step.earlier.keys() & extra.keys(),
            key=lambda w: (step.earlier[w] * extra[w], step.earlier[w], -w),
            default=step.first,
        )
