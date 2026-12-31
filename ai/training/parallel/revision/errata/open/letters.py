"""Align letters at Start and End, inside candidate spellings and between notices."""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.revision.errata.frequency import PATH

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping

    from ai.training.parallel.revision.errata.collect import Mention

type Change = tuple[str, str]
type Support = tuple[int, int, int]


class Interval(NamedTuple):
    """The two changing intervals and the bordering Masses or empty boundaries."""

    old: str
    new: str
    before: str
    after: str

    def width(self) -> int:
        """Count an adjacent exchange as a single movement."""
        if len(self.old) == 2 and self.old[::-1] == self.new:
            return 1
        return max(len(self.old), len(self.new))


def align(x: str, y: str) -> Interval | None:
    """Align differing words at common ends, preferring the longest prefix."""
    n = min(len(x), len(y))
    if x == y or not n or abs(len(x) - len(y)) > 2:
        return None
    p = q = 0
    while p < n and x[p] == y[p]:
        p += 1
    while p + q < n and x[-q - 1] == y[-q - 1]:
        q += 1
    if p + q < max(1, max(len(x), len(y)) - 2):
        return None
    return Interval(
        x[p : len(x) - q], y[p : len(y) - q], x[p - 1] if p else "", x[-q] if q else ""
    )


def leading(strings: list[str], piece: str) -> Iterator[str]:
    """Restrict a sorted list to one exact initial sequence."""
    start = bisect_left(strings, piece)
    end = bisect_left(strings, piece + "\U0010ffff", start)
    for i in range(start, end):
        yield strings[i]


class Inventory:
    """Hold all exact alphabetic forms of the earlier books in a two-ended index."""

    def __init__(self, counts: dict[str, int]) -> None:
        """Index both directions to avoid testing millions of impossible words."""
        self.freq = counts
        self.left: dict[int, list[str]] = defaultdict(list)
        self.right: dict[int, list[str]] = defaultdict(list)
        for w in counts:
            self.left[len(w)].append(w)
            self.right[len(w)].append(w[::-1])
        for bucket in (*self.left.values(), *self.right.values()):
            bucket.sort()

    @classmethod
    def load(cls) -> Inventory:
        """Read the case-sensitive counts, excluding the earlier note blocks."""
        with PATH.open(encoding="utf-8") as f:
            return cls(
                {
                    x: int(n)
                    for line in f
                    for x, n in [line.rstrip("\n").split("\t")]
                    if x.isalpha()
                }
            )

    def nearby(self, x: str) -> dict[str, Interval]:
        """Cover all eligible lengths and splits between the two unchanged ends."""
        possible = set()
        for n in range(max(1, len(x) - 2), len(x) + 3):
            shared = max(1, max(n, len(x)) - 2)
            # One of the ends must supply at least half the shared letters.
            k = (shared + 1) // 2
            possible.update(leading(self.left[n], x[:k]))
            possible.update(w[::-1] for w in leading(self.right[n], x[-k:][::-1]))
        return {w: c for w in possible if (c := align(x, w)) is not None}


class Transfers:
    """Count distinct observed spelling pairs carrying a particular change."""

    def __init__(self, pairs: set[Change]) -> None:
        """Store frequencies and possible new strings at each old interval."""
        self.seen = pairs
        self.changes: Counter[Change] = Counter()
        self.start: Counter[tuple[Change, str]] = Counter()
        self.end: Counter[tuple[Change, str]] = Counter()
        self.both: Counter[Interval] = Counter()
        self.replacements: dict[str, set[str]] = defaultdict(set)
        for a, b in pairs:
            cell = align(a, b)
            if cell is None:
                continue
            edit = (cell.old, cell.new)
            self.changes[edit] += 1
            self.start[(edit, cell.before)] += 1
            self.end[(edit, cell.after)] += 1
            self.both[cell] += 1
            self.replacements[cell.old].add(cell.new)

    @classmethod
    def directed(cls, rows: Iterable[Mention]) -> tuple[Transfers, Transfers]:
        """Orient the first table toward the word witnessed in the book."""
        pairs = {
            (q.x, q.y) if q.seen == 2 else (q.y, q.x) for q in rows if q.seen in {1, 2}
        }
        return cls(pairs), cls({(b, a) for a, b in pairs})

    def support(self, cell: Interval) -> Support:
        """Prefer both flanks, then either flank, then the raw transformation."""
        edit = (cell.old, cell.new)
        return (
            self.both[cell],
            self.start[(edit, cell.before)] + self.end[(edit, cell.after)],
            self.changes[edit],
        )

    def novel(
        self, x: str, known: Mapping[str, Interval]
    ) -> Iterator[tuple[str, Interval]]:
        """Write one observed change between matching flanks, including boundaries."""
        for i in range(len(x) + 1):
            for j in range(i, min(len(x), i + 2) + 1):
                if j - i == len(x):
                    continue
                old = x[i:j]
                before = x[i - 1] if i else ""
                after = x[j : j + 1]
                for new in self.replacements.get(old, ()):
                    c = Interval(old, new, before, after)
                    if c not in self.both:
                        continue
                    y = x[:i] + new + x[j:]
                    if y not in known and align(x, y) == c:
                        yield y, c
