"""Inspect distances to both ends of a changed paragraph when the wording around a slot agrees."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.evidence import NA, Arc, matrix
from ai.training.revisions.meaning.positions import DATA, DISTINCT, PAIRS

if TYPE_CHECKING:
    from collections.abc import Iterator

SOURCE = DATA / "train"
DIR = DATA / "offsets"


class Edge(NamedTuple):
    """One lowercase occurrence between partners with ordinary positional agreement."""

    x: int
    y: int
    signed: int
    pages_x: int
    pages_y: int


class Occurrence(NamedTuple):
    """Addresses and indicator of literal unchanged text on each side."""

    page: int
    old: int
    new: int
    before: int
    after: int
    left: int
    right: int
    size_x: int
    size_y: int

    def offsets(self, a: int, b: int) -> tuple[int, int]:
        """Measure each endpoint after accounting for changes inside the span."""
        start = self.after - self.before
        end = (b - self.after - self.size_y) - (a - self.before - self.size_x)
        if (self.left and start) or (self.right and end):
            raise ValueError("Error in boundary positions")
        return start, end


class Exchange(NamedTuple):
    """The observed signed change in distance from Start and End."""

    x: int
    y: int
    signed: int
    pages_x: int
    pages_y: int
    line: int
    page: int
    left: int
    right: int
    start: int
    end: int

    @property
    def kind(self) -> str:
        """Distinguish movement of the interval boundaries from merely changing words."""
        if self.start or self.end:
            return "displaced"
        return "isolated" if self.left and self.right else "aligned"


def links() -> dict[int, Edge]:
    """Select strict pairs with exactly one eligible occurrence and no direction ambiguity."""
    counts = memoryview(mapped(SOURCE / "ranges")).cast("I")[1::2]
    rows: dict[int, Edge] = {}
    for a, b in matrix(SOURCE, "arcs"):
        if not isinstance(a, Arc):
            raise TypeError("Expected direct observations")
        if a.changes != 1 or not a.lower or not a.flags & DISTINCT or not b.signed:
            continue
        x, y = (a.x, a.y) if a.first != NA else (a.y, a.x)
        if min(counts[x], counts[y]) >= 8:
            rows[min(a.first, a.second)] = Edge(x, y, b.signed, counts[x], counts[y])
    return rows


def uses(edges: dict[int, Edge]) -> dict[int, Occurrence]:
    """Recover the absolute indices and the two span widths."""
    names = (SOURCE / "centers").read_text(encoding="utf-8").splitlines()
    result: dict[int, Occurrence] = {}
    with (SOURCE / "windows").open("rb") as f:
        for i, line in enumerate(f):
            if i not in edges:
                continue
            fields = line.decode().split("\t")
            x, y = fields[8:10]
            e = edges[i]
            if x.casefold() != names[e.x] or y.casefold() != names[e.y]:
                raise ValueError("Wrong orientation")
            result[i] = Occurrence._make(
                (int(fields[0]), *map(int, fields[2:8]), len(x.split()), len(y.split()))
            )
    if edges.keys() != result.keys():
        raise ValueError("Missing source")
    return result


def lengths(rows: dict[int, Occurrence]) -> dict[int, tuple[int, int, int]]:
    """Look up paragraph lengths solely to establish distance to the right boundary."""
    wanted = {r.old for r in rows.values()}
    result: dict[int, tuple[int, int, int]] = {}
    with (PAIRS / "train.evidence.tsv").open("rb") as f:
        for line in f:
            old, _, tail = line.partition(b"\t")
            i = int(old)
            if i in wanted:
                new, a, b = map(int, tail.split(b"\t", 3)[:3])
                result[i] = new, a, b
    return result


def observations() -> Iterator[Exchange]:
    """Require unchanged text on one side to imply an unchanged distance on that side."""
    edges = links()
    rows = uses(edges)
    sizes = lengths(rows)
    for line, o in rows.items():
        new, a, b = sizes[o.old]
        start, end = o.offsets(a, b)
        if o.new != new:
            raise ValueError("Unmatched paragraph addresses")
        yield Exchange._make((*edges[line], line, o.page, o.left, o.right, start, end))


def read() -> Iterator[Exchange]:
    """Read the immutable training inventory, with no reference labels."""
    with (DIR / "shifts").open(encoding="ascii") as f:
        for line in f:
            yield Exchange._make(map(int, line.split()))


if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    with (DIR / "shifts").open("w", encoding="ascii") as f:
        for r in observations():
            counts[r.kind] += 1
            counts["left_only"] += bool(r.start and not r.end)
            counts["right_only"] += bool(r.end and not r.start)
            counts["both"] += bool(r.start and r.end)
            print(*r, file=f)
    print(dict(counts))
