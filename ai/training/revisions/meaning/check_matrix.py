"""Recount direct and indirect evidence with Python sets on the small rehearsal."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations, pairwise, product
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.evidence import NA, Arc, Pathway, Usage, matrix
from ai.training.revisions.meaning.positions import (
    CAPITALS,
    DATA,
    DISTINCT,
    EQUAL_OFFSET,
    LOWER,
    ROW,
    SOLE_CHANGE,
    spelling,
)

if TYPE_CHECKING:
    from pathlib import Path

type Pair = tuple[int, int]
type Frame = tuple[int, int, int, int]


class Row(NamedTuple):
    """An exchange between x and y on a particular page."""

    page: int
    x: int
    y: int
    sides: Frame
    flags: int
    index: int


type Rows = list[Row]
type Marks = dict[Pair, Rows]
type Pages = dict[Pair, set[int]]


def key(x: int, y: int) -> Pair:
    """Look up either direction."""
    return min(x, y), max(x, y)


def groups(path: Path) -> tuple[Marks, Pages]:
    """Preserve page identities through every count."""
    marks: Marks = defaultdict(list)
    pages: Pages = defaultdict(set)
    for p, x, y, a, b, c, d, f, i in ROW.iter_unpack(path.read_bytes()):
        marks[key(x, y)].append(Row(p, x, y, (a, b, c, d), f, i))
        pages[(x, y)].add(p)
    return marks, pages


def direct(rows: Rows, labels: list[str]) -> Arc:
    """Independently count directions and different earlier and later positions."""
    x, y = key(rows[0].x, rows[0].y)
    f = [row for row in rows if row.x == x]
    b = [row for row in rows if row.x == y]
    separate = any(
        a.page != q.page and set(a.sides).isdisjoint(q.sides) for a in f for q in b
    )

    def count(flag: int) -> int:
        return len({row.page for row in rows if row.flags & flag})

    return Arc(
        x,
        y,
        spelling(labels[x], labels[y]),
        len({row.page for row in rows}),
        len(rows),
        len({row.page for row in f}),
        len({row.page for row in b}),
        count(SOLE_CHANGE),
        count(EQUAL_OFFSET),
        len({row.page for row in rows if not row.flags & EQUAL_OFFSET}),
        len({row.sides for row in rows}),
        len({row.sides[1:3] for row in rows}),
        int(separate),
        count(LOWER),
        count(CAPITALS),
        min((row.index for row in f), default=NA),
        min((row.index for row in b), default=NA),
    )


def partners(marks: Marks, labels: list[str]) -> dict[Pair, list[int]]:
    """Build all allowed paths through four separate pages from first principles."""
    links: dict[int, set[int]] = defaultdict(set)
    for (x, y), rows in marks.items():
        if len({row.page for row in rows}) >= 2:
            links[x].add(y)
            links[y].add(x)
    shared: dict[Pair, list[int]] = defaultdict(list)
    for z, partners in sorted(links.items()):
        if len(partners) > 64:
            continue
        for x, y in combinations(sorted(partners), 2):
            if (x, y) in marks or not spelling(labels[x], labels[y]):
                continue
            a, b = marks[key(x, z)], marks[key(y, z)]
            pages = {row.page for row in a} | {row.page for row in b}
            if len(pages) >= 4:
                shared[(x, y)].append(z)
    return shared


def paths(pair: Pair, via: list[int], pages: Pages, labels: list[str]) -> Pathway:
    """Count shared starts, shared ends, ordered paths and spelling conditions."""
    x, y = pair

    def rank(z: int) -> int:
        return min(
            len(pages[(x, z)] | pages[(z, x)]), len(pages[(y, z)] | pages[(z, y)])
        )

    def separate(a: Pair, b: Pair) -> bool:
        return any(u != v for u in pages[a] for v in pages[b])

    best = max(via, key=rank)
    return Pathway(
        x,
        y,
        spelling(labels[x], labels[y]),
        len(via),
        rank(best),
        sum(separate((x, z), (z, y)) for z in via),
        sum(separate((y, z), (z, x)) for z in via),
        sum(separate((x, z), (y, z)) for z in via),
        sum(separate((z, x), (z, y)) for z in via),
        sum(
            bool(
                spelling(labels[x], labels[z])
                & spelling(labels[y], labels[z])
                & DISTINCT
            )
            for z in via
        ),
        sum(
            any(
                len(set(ids)) == 4
                for ids in product(
                    pages[(x, z)], pages[(z, x)], pages[(y, z)], pages[(z, y)]
                )
            )
            for z in via
        ),
        best,
    )


type Visits = dict[int, Frame]


def occupied(a: Visits, b: Visits) -> Usage:
    """Completely remove any joint article before intersecting ordinary positions."""
    left = [a[u] for u in a.keys() - b.keys()]
    right = [b[u] for u in b.keys() - a.keys()]
    left_cells = {(i, t) for f in left for i, t in enumerate(f) if t}
    right_cells = {(i, t) for f in right for i, t in enumerate(f) if t}
    return Usage(
        len(a.keys() & b.keys()),
        len(left_cells & right_cells),
        len({t for _, t in left_cells} & {t for _, t in right_cells}),
        len({(u, v) for _, u, v, _ in left} & {(u, v) for _, u, v, _ in right}),
        len(
            {(u, v) for u, _, _, v in left if u and v}
            & {(u, v) for u, _, _, v in right if u and v}
        ),
        len(left_cells & {(3 - i, t) for i, t in right_cells}),
        len({(u, v) for _, u, v, _ in left} & {(v, u) for _, u, v, _ in right}),
        len(left_cells),
        len(right_cells),
    )


def check(folder: Path) -> None:
    """Check all fields of both matrices against the uncollapsed records."""
    labels = (folder / "centers").read_text(encoding="utf-8").splitlines()
    marks, pages = groups(folder / "edits")
    skip = {row.page for values in marks.values() for row in values}
    via = partners(marks, labels)
    print("arcs pathways", len(marks), len(via))
    data = (folder / "samples").read_bytes()
    starts = [
        pos for pos, _ in Struct("<2I").iter_unpack((folder / "ranges").read_bytes())
    ]
    sample = Struct("<5I")
    visits: list[Visits] = []
    for a, b in pairwise(starts):
        group: Visits = {
            p: (u, v, w, z)
            for p, u, v, w, z in sample.iter_unpack(data[20 * a : 20 * b])
        }
        if len(group) != b - a or not skip.isdisjoint(group):
            raise ValueError("Repeated or ineligible article")
        visits.append(group)
    for table in ("arcs", "pathways"):
        for row, usage in matrix(folder, table):
            pair = row.x, row.y
            want = (
                direct(marks.pop(pair), labels)
                if table == "arcs"
                else paths(pair, via.pop(pair), pages, labels)
            )
            if want != row:
                raise ValueError((row, want))
            result = occupied(visits[row.x], visits[row.y])
            if result != usage:
                raise ValueError((row, usage, result))
    if marks or via:
        raise ValueError("Unrecorded evidence")


if __name__ == "__main__":
    check(DATA / "dev")
