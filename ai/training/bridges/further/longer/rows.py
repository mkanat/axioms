"""Find two ways to vary one old word while keeping its flanks fixed."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.further.discover import WORK, digest, exclude
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.sets import ORDERS, read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.bridges.sets import Four, Link, Pair, Words

DIR = WORK / "longer"
PANELS = ("both", "second", "third")
type At = tuple[int, int, int, int]
type Observation = tuple[int, str, int]
type Conditions = dict[Link, list[Observation]]
type Times = list[tuple[int, int]]


class Frame(NamedTuple):
    """The old group, direction, two members and two immediate flanks."""

    group: int
    sign: int
    i: int
    j: int
    left: int
    right: int

    def proposed(self, roots: list[Words]) -> bool:
        """Compare the original pairing only after choice of the new words."""
        return (self.i, self.j) in ORDERS[roots[self.group].winner]


class Case(NamedTuple):
    """Keep all four real witnesses of the two changes."""

    frame: Frame
    words: Four
    outer: At
    ends: At


class Change(NamedTuple):
    """One pair of new words aligned through one pair of original words."""

    x: str
    y: str
    outer: Link
    sx: Times
    sy: Times
    possible: set[Link]


def different_books(a: Change, b: Change) -> At | None:
    """Prefer earliest absolute positions, one per distinct book."""
    for x, y, u, v in product(a.sx, a.sy, b.sx, b.sy):
        if len({x[0], y[0], u[0], v[0]}) == 4:
            return x[1], y[1], u[1], v[1]
    return None


def frame_at(t: Index, end: int, sign: int, panel: str) -> tuple[Link, Link] | None:
    """Read the flanks without following a paragraph boundary into another row."""
    left, right = t.text[end - 2], t.text[end + 1]
    need_left = panel == "both" or (panel == "second") == (sign < 0)
    need_right = panel == "both" or (panel == "second") == (sign > 0)
    if (need_left and not left) or (need_right and not right):
        return None
    return (left, right), (
        t.text[end - 3] if need_left else -1,
        t.text[end + 2] if need_right else -1,
    )


def forbidden(x: str, y: str, avoid: set[Pair]) -> bool:
    """Apply the earlier complete utterance and narrow local screens symmetrically."""
    return (min(x, y), max(x, y)) in avoid


def changes(
    rows: Conditions,
    priority: dict[str, Link],
    avoid: set[Pair],
    starts: list[int],
    limit: int | None,
) -> dict[Link, list[Change]]:
    """Cover all observations in the exclusion even when the inventory is capped."""
    contexts: dict[str, set[Link]] = defaultdict(set)
    result: dict[Link, list[Change]] = defaultdict(list)
    for outer, values in rows.items():
        for _, w, _ in values:
            contexts[w].add(outer)
    for outer in sorted(rows):
        groups: dict[int, dict[str, dict[int, int]]] = defaultdict(dict)
        for i, w, end in rows[outer]:
            book = bisect_right(starts, end) - 1
            seen = groups[i].setdefault(w, {})
            seen[book] = min(end, seen.get(book, end))
        first = {
            i: {
                w: sorted(members[w].items())
                for w in sorted(members, key=priority.__getitem__)[:limit]
            }
            for i, members in groups.items()
        }
        for i, j in combinations(sorted(first), 2):
            for x, y in product(first[i], first[j]):
                if not forbidden(x, y, avoid):
                    result[(i, j)].append(
                        Change(
                            x,
                            y,
                            outer,
                            first[i][x],
                            first[j][y],
                            contexts[x] | contexts[y],
                        )
                    )
    return result


def select(frame: Frame, pool: list[Change], avoid: set[Pair]) -> Case | None:
    """Discard all alternate shared outer pairs before testing the four books."""
    best = None
    for a, b in combinations(pool, 2):
        if not a.possible.isdisjoint(b.possible):
            continue
        if any(forbidden(x, y, avoid) for x, y in product((a.x, a.y), (b.x, b.y))):
            continue
        words = a.x, a.y, b.x, b.y
        order = digest(words)
        if best and order > best[0]:
            continue
        at = different_books(a, b)
        if at:
            candidate = order, Case(frame, words, (*a.outer, *b.outer), at)
            best = candidate if best is None else min(best, candidate)
    return None if best is None else best[1]


class Origins(NamedTuple):
    """Keep the earlier observations separate from the choices of signs and rows."""

    text: Index
    starts: list[int]
    roots: list[Words]
    avoid: set[Pair]


def candidates(
    origins: Origins,
    n: int,
    sign: int,
    words: dict[str, At],
    panel: str,
) -> Iterator[Case]:
    """Enumerate one original group and one direction at a time."""
    t, starts, roots, avoid = origins
    rows: dict[Link, Conditions] = defaultdict(dict)
    priority = {}
    for w, (i, _, books, first) in words.items():
        a, b = t.ids[roots[n].words[i]], t.ids[w]
        priority[w] = (-books, first)
        for end in t.witnesses([a, b] if sign == 1 else [b, a], 2):
            item = frame_at(t, end, sign, panel)
            if item is not None:
                inner, outer = item
                rows[inner].setdefault(outer, []).append((i, w, end))
    for (left, right), conditions in rows.items():
        if len(conditions) < 2:
            continue
        pool = changes(
            conditions, priority, avoid, starts, None if panel == "both" else 5
        )
        for (i, j), values in pool.items():
            chosen = select(Frame(n, sign, i, j, left, right), values, avoid)
            if chosen:
                yield chosen


def disjoint(pool: Sequence[Case], seed: int = 0) -> list[Case]:
    """Reserve a spelling once per panel, irrespective of the old pairing."""
    result = []
    used = set()
    for row in sorted(pool, key=lambda g: (digest(g.words, f"draw/{seed}/"), g)):
        if used.isdisjoint(row.words):
            used.update(row.words)
            result.append(row)
    return result


def write(name: str, pool: Sequence[Case]) -> None:
    """Save absolute ends of the central adjacencies alongside the choices."""
    with (DIR / f"{name}.tsv").open("w", encoding="utf-8") as f:
        for case in pool:
            print(*case.frame, *case.words, *case.outer, *case.ends, sep="\t", file=f)


def load(name: str) -> list[Case]:
    """Restore the assignments without a fresh search through the text."""
    result = []
    with (DIR / f"{name}.tsv").open(encoding="utf-8") as f:
        for line in f:
            fields = line.split()
            frame = Frame(*map(int, fields[:6]))
            x, y, u, v = fields[6:10]
            p, q, s, h, a, b, c, d = map(int, fields[10:])
            result.append(Case(frame, (x, y, u, v), (p, q, s, h), (a, b, c, d)))
    return result


def observations() -> dict[Link, dict[str, At]]:
    """Read the saved exclusivity and two-book counts."""
    views: dict[Link, dict[str, At]] = defaultdict(dict)
    with (WORK / "origins.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            w, *ints = line.split()
            n, d, i, count, k, p = map(int, ints)
            views[(n, d)][w] = i, count, k, p
    return views


def run() -> None:
    """Read only B observations saved in the preceding study."""
    DIR.mkdir(exist_ok=True)
    index = Index(HERE)
    books = Books.find(Index(PG / "index"))
    starts = books.starts[: books.cut + 1]
    roots = read()
    views = observations()
    avoid = exclude(index, {w for view in views.values() for w in view})
    origins = Origins(index, starts, roots, avoid)
    for panel in PANELS:
        pool = sorted(
            case
            for (n, d), view in views.items()
            for case in candidates(origins, n, d, view, panel)
        )
        chosen = disjoint(pool)
        for name, sub in ((f"{panel}-all", pool), (panel, chosen)):
            write(name, sub)
            counts = Counter(g.frame.proposed(roots) for g in sub)
            groups = Counter(g.frame.group for g in sub)
            print(
                name,
                len(sub),
                dict(counts),
                "original groups",
                len(groups),
                groups.most_common(5),
                flush=True,
            )


if __name__ == "__main__":
    run()
