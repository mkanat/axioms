"""Use the interior of one inferred interval to align the interior of another."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

LIMIT = 9
NAMES = ("terminal", "initial", "exposure", "shuffle", "include")
BUCKETS = 1 + 2 * len(NAMES)
type Key = tuple[int, int, int]


@dataclass(slots=True)
class Places:
    """Count all letters-only interior occurrences and the two limiting positions."""

    visits: int = 0
    first: int = 0
    last: int = 0

    def add(self, *, first: bool, last: bool) -> None:
        """Treat a one-word interior as occupying both edges."""
        self.visits += 1
        self.first += first
        self.last += last

    def fields(self) -> tuple[int, int, int]:
        """Write the three observed counts."""
        return self.visits, self.first, self.last


class Evidence(NamedTuple):
    """Keep marginal and joint counts so that one endpoint can be removed exactly."""

    all: Places
    words: dict[int, Places]
    endpoints: dict[int, Places]
    cells: dict[tuple[int, int], Places]

    def record(self, x: int, z: int, *, first: bool, last: bool) -> None:
        """Accumulate the two margins and their intersection."""
        key = (x, z)
        for p in (self.all, self.words[x], self.endpoints[z], self.cells[key]):
            p.add(first=first, last=last)


ZERO = Places()


def origins(folder: Path) -> list[Key]:
    """Read the proposed one- or two-word left edge and one-word right edge."""
    with (folder / "origins.tsv").open(encoding="utf-8") as f:
        return [(int(a), int(b), int(z)) for a, b, z in (s.split() for s in f)]


def confirmed(table: Index, key: Key) -> Iterator[tuple[int, int]]:
    """Align the earliest observed endpoint with the final Mass of the opener."""
    a, b, z = key
    for p in table.witnesses((a, b), 2 if a else 1):
        for d in range(1, LIMIT + 1):
            word = table.text[p + d]
            if not word:
                break
            if word == z:
                if d > 1:
                    yield p, d
                break


def collect(table: Index, group: list[Key]) -> Evidence:
    """Count confirmed spans once per position and endpoint spelling."""
    singles = {(b, z) for a, b, z in group if not a}
    e = Evidence(
        Places(), defaultdict(Places), defaultdict(Places), defaultdict(Places)
    )
    t = table.text
    for a, b, z in group:
        if a and (b, z) in singles:
            continue
        for p, d in confirmed(table, (a, b, z)):
            for j in range(1, d):
                x = t[p + j]
                if table.words[x].isalpha():
                    e.record(x, z, first=j == 1, last=j + 1 == d)
    return e


def save(e: Evidence, folder: Path) -> None:
    """Write sparse counts and both margins with 0 reserved for a total."""
    with (folder / "evidence.tsv").open("w", encoding="utf-8") as f:
        print(0, 0, *e.all.fields(), sep="\t", file=f)
        for x, counts in sorted(e.words.items()):
            print(x, 0, *counts.fields(), sep="\t", file=f)
        for z, counts in sorted(e.endpoints.items()):
            print(0, z, *counts.fields(), sep="\t", file=f)
        for (x, z), counts in sorted(e.cells.items()):
            print(x, z, *counts.fields(), sep="\t", file=f)


def load(folder: Path) -> Evidence:
    """Recover the integer observations used to assign a role to a new occurrence."""
    words: dict[int, Places] = {}
    endpoints: dict[int, Places] = {}
    cells: dict[tuple[int, int], Places] = {}
    with (folder / "evidence.tsv").open(encoding="utf-8") as f:
        total = Places(*map(int, next(f).split()[2:]))
        for row in f:
            x, z, n, first, last = map(int, row.split())
            cell = Places(n, first, last)
            if not z:
                words[x] = cell
            elif not x:
                endpoints[z] = cell
            else:
                cells[(x, z)] = cell
    return Evidence(total, words, endpoints, cells)


def unrelated(table: Index) -> list[int]:
    """Make the next alphabetic word by corpus frequency supply a control role."""
    ordered = sorted(
        (x for x, w in enumerate(table.words) if w.isalpha()), key=table.frequency
    )
    result = [0] * len(table.words)
    for j, x in enumerate(ordered):
        result[x] = ordered[j + 1 if j + 1 < len(ordered) else j - 1]
    return result


class Roles:
    """Compare the two observed edge fractions, excluding a proposed endpoint."""

    def __init__(self, table: Index, evidence: Evidence) -> None:
        """Transfer roles without looking up whether x was seen next to z."""
        self.table = table
        self.other = unrelated(table)
        self.e = evidence

    def categories(self, x: int, z: int) -> tuple[int, ...]:
        """0 means no usable split. The other codes index paired columns."""
        e = self.e
        left = e.words.get(x, ZERO)
        used = e.cells.get((x, z), ZERO)
        total = e.endpoints.get(z, ZERO)
        n = left.visits - used.visits
        available = e.all.visits - total.visits
        terminal = initial = common = 0
        if n >= 8:
            terminal = 1 + int(
                (left.last - used.last) * available > (e.all.last - total.last) * n
            )
            initial = 3 + int(
                (left.first - used.first) * available > (e.all.first - total.first) * n
            )
            common = 5 + int(self.table.frequency(x) >= 10_000)
        y = self.other[x]
        other = e.words.get(y, ZERO)
        discarded = e.cells.get((y, z), ZERO)
        other_n = other.visits - discarded.visits
        shuffled = 0
        if other_n >= 8:
            shuffled = 7 + int(
                (other.last - discarded.last) * available
                > (e.all.last - total.last) * other_n
            )
        including = 0
        if left.visits >= 8:
            including = 9 + int(left.last * e.all.visits > e.all.last * left.visits)
        return terminal, initial, common, shuffled, including


def prefixes(table: Index, key: Key) -> Iterator[tuple[int, int, bool]]:
    """Stop at End or the first z. Yield distance, last visible x and closure."""
    a, b, z = key
    t = table.text
    for p in table.witnesses((a, b), 2 if a else 1):
        for d in range(2, LIMIT + 1):
            x = t[p + d - 1]
            if x in {0, z}:
                break
            if table.words[x].isalpha():
                yield d, x, t[p + d] == z


def columns(roles: Roles, group: Iterable[Key], folder: Path) -> None:
    """Recount the original columns after grouping x by a role from other endpoints."""
    with (folder / "roles.tsv").open("w", encoding="utf-8") as f:
        for key in group:
            totals = [0] * (2 * BUCKETS * (LIMIT - 1))
            memo: dict[int, tuple[int, ...]] = {}
            for d, x, closed in prefixes(roles.table, key):
                if x not in memo:
                    memo[x] = (0, *(k for k in roles.categories(x, key[2]) if k))
                for choice in memo[x]:
                    j = 2 * ((d - 2) * BUCKETS + choice)
                    totals[j] += 1
                    totals[j + 1] += closed
            print(*key, *totals, sep="\t", file=f)


if __name__ == "__main__":
    t = Index(HERE)
    selected = origins(WORK)
    evidence = collect(t, selected)
    print(
        len(selected),
        "candidates",
        evidence.all.fields(),
        len(evidence.words),
        len(evidence.cells),
        flush=True,
    )
    save(evidence, WORK)
    columns(Roles(t, evidence), selected, WORK)
