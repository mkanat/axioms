"""Keep reusable columns observed at the ends of and inside Collections."""

from __future__ import annotations

import struct
from array import array
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK
from ai.training.interval_end.roles import BUCKETS, LIMIT, Roles, load

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.roles import Key

UNKNOWN = -1
ABSTAIN = -2
type Value = tuple[int, int]
type Origin = tuple[int, int]


class Direct(NamedTuple):
    """Top next Mass, its count and the size of its observed column."""

    word: int
    hits: int
    size: int


NONE = Direct(ABSTAIN, 0, 0)


class Column(NamedTuple):
    """Six checks on one signed distance, in the order from collect.cpp."""

    raw: int
    first: int
    available: int
    pending: int
    books: int
    preceding: int


class Interval(NamedTuple):
    """Store distinct types of evidence for a given width and endpoint."""

    z: int
    witnesses: int
    open: Value
    backward: Value
    exact: Value
    pooled: Value
    omitted: Value
    roles: tuple[int, ...]
    strong: bool
    reflected: bool
    shifted: Value
    hidden: Value


def position(vals: list[int], d: int) -> Column:
    """Get one of the 18 position columns from the unfiltered count row."""
    k = (d - 1 if d > 0 else 8 - d) * 6 + 4
    return Column(*vals[k : k + 6])


def rates(folder: Path) -> dict[Key, list[int]]:
    """Read both the unsplit and role-constrained alphabetic columns."""
    with (folder / "roles.tsv").open(encoding="utf-8") as f:
        result = {}
        for text in f:
            a, b, z, *w = map(int, text.split())
            if len(w) != 2 * BUCKETS * (LIMIT - 1):
                raise ValueError("Incomplete role counts")
            result[(a, b, z)] = w
    return result


def group(
    text: str, fit: dict[Key, list[int]]
) -> Iterator[tuple[Origin, int, Interval]]:
    """Attach distinct signed and conditioned counts to each original width."""
    right, left, raw, mask, *row = map(int, text.split())
    combined = fit.pop((row[0], row[1], row[2])) if right else []
    s = sum(row[10:58:6])
    n = sum(row[12:58:6])
    selected = bool(right and sum(row[11:58:6]) * 2 >= row[3])
    reflected = bool(left and sum(row[65::6]) * 2 >= row[3])
    for d in range(2, LIMIT + 1):
        p = position(row, d)
        q = position(row, -d)
        other = position(row, d ^ 1)
        r = 2 * BUCKETS * (d - 2)
        yield (
            (row[0], row[1]),
            d,
            (
                Interval(
                    row[2],
                    p.raw,
                    (p.first, p.pending) if right else (0, 0),
                    (q.first, q.pending) if left else (0, 0),
                    (p.raw, p.available) if raw else (0, 0),
                    (s, n) if raw else (0, 0),
                    (s - p.raw, n - p.available) if mask & (1 << (d - 2)) else (0, 0),
                    tuple(combined[r : r + 2 * BUCKETS]),
                    selected,
                    reflected,
                    (other.first, other.pending) if selected else (0, 0),
                    (other.raw, other.available)
                    if mask & (1 << (d - 2)) and 2 * (s - p.raw) >= row[3]
                    else (0, 0),
                )
            ),
        )


def intervals(folder: Path) -> dict[Origin, list[list[Interval]]]:
    """Arrange candidate closings by the visible origin and the distance to fill."""
    fit = rates(folder)
    result: dict[Origin, list[list[Interval]]] = defaultdict(
        lambda: [[] for _ in range(LIMIT + 1)]
    )
    with (folder / "selected.tsv").open(encoding="utf-8") as stream:
        for text in stream:
            for origin, d, cell in group(text, fit):
                result[origin][d].append(cell)
    if fit:
        raise ValueError("Unknown conditioning key")
    return dict(result)


class Columns:
    """Obtain all precomputed columns by exact word IDs in B."""

    def __init__(self, index: Path = HERE, folder: Path = WORK) -> None:
        """Load fixed counts only once."""
        self.table = Index(index)
        self.roles = Roles(self.table, load(folder))
        self.intervals = intervals(folder)
        self.second: dict[int, Direct] = {}
        self.final: dict[int, Direct] = {}
        self.stride = len(self.table.words)
        with (folder / "suffix").open("rb") as f:
            for a, b, x, y, n, total, z, m, both in struct.iter_unpack("=9I", f.read()):
                self.final[(a * self.stride + b) * self.stride + x] = Direct(
                    y, n, total
                )
                if not b and both:
                    self.second[x] = Direct(z, m, both)

    def nearest(self, given: list[int]) -> tuple[int, Direct]:
        """Prefer a corroborated long suffix. Unknown spellings cannot match."""
        x = given[-1]
        if x < 1:
            return 0, NONE
        if len(given) >= 2 and given[-2] > 0:
            stride = self.stride
            pair = given[-2] * stride + x
            if len(given) >= 3 and given[-3] > 0:
                longest = self.final.get(given[-3] * stride * stride + pair)
                if longest:
                    return 3, longest
            if found := self.final.get(pair):
                return 2, found
        return 1, self.final[x]


class Pairs:
    """Check actual or predicted adjacencies outside the writing procedure."""

    def __init__(self, folder: Path = WORK) -> None:
        """Use the exact witnesses including paragraph End."""
        data = array("I")
        with (folder / "pairs").open("rb") as src:
            data.frombytes(src.read())
        self.observed = {data[i] * 2**32 + data[i + 1] for i in range(0, len(data), 2)}

    def contains(self, x: int, z: int) -> bool:
        """Unknown is distinct from End."""
        return x > 0 and z >= 0 and (x * 2**32 + z) in self.observed
