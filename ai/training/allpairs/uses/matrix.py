"""Use training witnesses of one spelling as local coordinates."""

from __future__ import annotations

from collections import Counter, defaultdict
from math import isqrt
from random import Random
from typing import TYPE_CHECKING

from ai.training.homographs.evidence import COMMON
from ai.training.homographs.panel import ROOT, SIDES

if TYPE_CHECKING:
    from ai.training.completion.index import Index


type Columns = dict[int, dict[int, int]]
type Rows = dict[int, set[int]]
type Links = dict[int, Counter[int]]
SCALE = 10**9


def overlap(n: int, a: int, b: int) -> int:
    """Return the normalized intersection of two sets, rounded down to billionths."""
    return isqrt((n * SCALE) ** 2 // (a * b)) if n else 0


def columns(index: Index, name: int) -> Columns:
    """Set zero at the first occurrence per training abstract."""
    result: Columns = defaultdict(dict)
    with (ROOT / "index" / "text").open("rb") as stream:
        prev = -1
        for pos in sorted(index.witnesses([name], 1)):
            if pos < prev:
                continue
            row = index.row(pos)
            start, end = index.starts[row : row + 2]
            prev = end
            lo = max(pos - SIDES, start)
            hi = min(pos + SIDES + 1, end - 1)
            stream.seek(lo * 4)
            for d, x in enumerate(
                memoryview(stream.read((hi - lo) * 4)).cast("I"), lo - pos
            ):
                if (
                    x != name
                    and index.frequency(x) <= COMMON
                    and index.words[x].isalpha()
                ):
                    result[d][pos] = x
    return result


def transpose(cols: Columns, *, shuffle: bool = False) -> Rows:
    """Invert by witness ID, optionally permuting values within occupied columns."""
    rows: Rows = defaultdict(set)
    rng = Random(1949)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - deterministic control
    for col in cols.values():
        words = list(col.values())
        if shuffle:
            rng.shuffle(words)
        for pos, w in zip(col, words, strict=True):
            rows[pos].add(w)
    return dict(rows)


def invert(rows: Rows) -> Rows:
    """Map each cue to training origins."""
    witnesses: Rows = defaultdict(set)
    for pos, words in rows.items():
        for w in words:
            witnesses[w].add(pos)
    return dict(witnesses)


class Components:
    """Close pairwise links to sets of reachable symbols."""

    def __init__(self) -> None:
        """Start with no links."""
        self.parent: dict[int, int] = {}

    def root(self, w: int) -> int:
        """Return the component ID."""
        p = self.parent
        p.setdefault(w, w)
        while p[w] != w:
            p[w] = p[p[w]]
            w = p[w]
        return w

    def sizes(self) -> tuple[int, int, int]:
        """Count nontrivial groups, their members and the largest group."""
        counts = Counter(self.root(w) for w in self.parent)
        return len(counts), len(self.parent), max(counts.values(), default=0)

    def join(self, x: int, y: int) -> None:
        """Join two components."""
        a, b = self.root(x), self.root(y)
        self.parent[max(a, b)] = min(a, b)


class Cell:
    """For each cue, look up other cues in the same centered rows."""

    def __init__(self, rows: Rows, wanted: set[int]) -> None:
        """Build components on all cues, caching only queried rows."""
        self.witnesses = invert(rows)
        self.links: Links = {}
        self.all = Components()
        self.best = Components()
        for x, origins in self.witnesses.items():
            if len(origins) < 2 and x not in wanted:
                continue
            counts = Counter(y for o in origins for y in rows[o] if y != x)
            if x in wanted:
                self.links[x] = counts
            leaders: list[int] = []
            high = 0
            for y, n in counts.items():
                if n < 2:
                    continue
                self.all.join(x, y)
                score = overlap(n, len(origins), len(self.witnesses[y]))
                if score > high:
                    leaders.clear()
                    high = score
                if score == high:
                    leaders.append(y)
            for y in leaders:
                self.best.join(x, y)

    def compare(self, x: int, y: int) -> tuple[int, int, int, int]:
        """Return shared origins, shared third Masses and two closures."""
        if x not in self.links or y not in self.links:
            return 0, 0, 0, 0
        a, b = self.links[x], self.links[y]
        n = len(self.witnesses[x]) if x == y else a[y]
        if len(a) > len(b):
            a, b = b, a
        return (
            overlap(n, len(self.witnesses[x]), len(self.witnesses[y])),
            overlap(sum(z in b for z in a), len(a), len(b)),
            int(self.best.root(x) == self.best.root(y)),
            int(self.all.root(x) == self.all.root(y)),
        )
