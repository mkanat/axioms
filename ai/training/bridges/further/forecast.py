"""Choose partners and the book positions to offer them with E still hidden."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import best, edge
from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK
from ai.training.bridges.further.prepare import SIZES, groups
from ai.training.bridges.propose import Offer, Profile, letters, priority
from ai.training.bridges.sets import EDGES, ORDERS, read
from ai.training.bridges.tables import PG, SIGNS, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.compare import Methods, Winners
    from ai.training.bridges.further.discover import Group
    from ai.training.bridges.sets import Four, Link, Words

type Positions = dict[tuple[int, int], int]
type Assignments = dict[str, tuple[int, ...]]


def observed(vocabulary: set[str]) -> dict[str, Positions]:
    """Recover original group, sign and unique permitted member at that sign."""
    found: dict[str, Positions] = {w: {} for w in vocabulary}
    with (WORK / "origins.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            w, n, d, i, *_ = line.split()
            if w in found:
                found[w][(int(n), int(d))] = int(i)
    return found


class Agreement(NamedTuple):
    """Count distinct original groups supporting an opportunity or assignment."""

    partial: int
    paired: int
    total: int


def count(a: Positions, b: Positions, roots: list[Words]) -> Agreement:
    """Keep the partial opportunities fixed while testing the specific links."""
    partial = set()
    paired = set()
    for key in a.keys() & b.keys():
        n, _ = key
        i, j = a[key], b[key]
        if i == j:
            continue
        partial.add(n)
        if edge(i, j) in ORDERS[roots[n].winner]:
            paired.add(n)
    return Agreement(
        len(partial), len(paired), len({n for n, _ in a.keys() | b.keys()})
    )


class Reader:
    """Cache a limited number of signed cells when a new word recurs."""

    def __init__(self, cells: Cells) -> None:
        """Leave unobserved words with zero occurrences."""
        self.total = cells.totals
        self.side = lru_cache(maxsize=256)(cells.side)

    def profile(self, words: Four) -> Profile:
        """Recover exactly the four words for a comparison, with both signs."""
        return Profile(
            [self.total.get(w, 0) for w in words],
            {
                d: [self.side(w, d) if w in self.total else {} for w in words]
                for d in SIGNS
            },
        )


def compare(
    words: Four,
    link: Link,
    p: Agreement,
    b: Profile,
    d: Profile,
) -> dict[str, Fraction]:
    """Use the same two words for every control."""
    i, j = link
    x, y = words[i], words[j]
    values = {
        "partial": Fraction(p.partial),
        "aligned": Fraction(p.paired),
        "partial_share": Fraction(p.partial, p.total),
        "aligned_share": Fraction(p.paired, p.total),
        "spelling": Fraction(2 * letters(x, y), len(x) + len(y)),
    }
    for name, t in (("b", b), ("d", d)):
        present = min(t.totals[i], t.totals[j]) > 0
        values[f"size_{name}"] = t.size(i, j) if present else Fraction()
        values[f"neighbors_{name}"] = t.shared(i, j) if present else Fraction()
    return values


def decisions(
    g: Group,
    roots: list[Words],
    positions: dict[str, Positions],
    b: Profile,
    d: Profile,
) -> Assignments:
    """Assign every donor and every recipient exactly once in each pairing."""
    selected = tuple(sorted(set(g.row.votes(roots))))
    controls: Methods = defaultdict(dict)
    for i, j in EDGES:
        p = count(positions[g.words[i]], positions[g.words[j]], roots)
        values = compare(g.words, (i, j), p, b, d)
        for name, value in values.items():
            controls[name][(i, j)] = value
    return {
        "original": selected,
        "crossed": tuple(k for k in range(3) if k not in selected),
        "uniform": (0, 1, 2),
        **{name: best(pairs) for name, pairs in controls.items()},
    }


def place(
    n: int, sign: int, blocked: set[str], previous: tuple[Profile, Profile], d: Profile
) -> Iterator[Offer]:
    """Each donor can offer up to five neighbors exclusive to it in D."""
    a, b = previous
    past = blocked.union(*a.sides[sign], *b.sides[sign])
    sides = d.sides[sign]
    current = Counter(w for side in sides for w in side)
    for i, cell in enumerate(sides):
        choices = [
            (w, r)
            for w, r in cell.items()
            if r.books >= 2 and w.isalpha() and w not in past and current[w] == 1
        ]
        for rank, (w, r) in enumerate(sorted(choices, key=priority)[:5], 1):
            yield Offer(n, sign, i, rank, w, *r)


def hypotheses(size: int) -> list[Assignments]:
    """Read the full list of tied pairings for each comparison."""
    result = []
    with (WORK / f"{size}.predictions").open(encoding="utf-8") as stream:
        names = next(stream).split()
        for line in stream:
            selections: dict[str, Winners] = {}
            for name, k in zip(names, line.split(), strict=True):
                selections[name] = tuple(map(int, k))
            result.append(selections)
    return result


def offers(size: int) -> Iterator[Offer]:
    """Read ranked positions per group, prior to any confirmation."""
    with (WORK / f"{size}.offers").open(encoding="utf-8") as stream:
        for line in stream:
            n, s, i, k, w, count, books, p = line.split()
            yield Offer(
                int(n), int(s), int(i), int(k), w, int(count), int(books), int(p)
            )


def run() -> None:
    """Reuse the same discoveries and vary just the supply of new positions."""
    roots = read()
    old = {x for g in roots for x in g.words}
    items = groups()
    p = Index(PG / "index")
    positions = observed({x for g in items for x in g.words})
    first = Reader(Cells(WORK, "a", Index(TATOEBA / "index")))
    books = Reader(Cells(WORK, "b", p))
    for size in SIZES:
        new = Reader(Cells(WORK, f"d{size}", p))
        counts: Counter[int] = Counter()
        with (
            (WORK / f"{size}.predictions").open("w", encoding="utf-8") as ranks,
            (WORK / f"{size}.offers").open("w", encoding="utf-8") as output,
        ):
            for n, g in enumerate(items):
                a, b, d = (t.profile(g.words) for t in (first, books, new))
                methods = decisions(g, roots, positions, b, d)
                if not n:
                    print(*methods, sep="\t", file=ranks)
                print(
                    *("".join(map(str, row)) for row in methods.values()),
                    sep="\t",
                    file=ranks,
                )
                for sign in SIGNS:
                    for trial in place(n, sign, old.union(g.words), (a, b), d):
                        print(*trial, sep="\t", file=output)
                        counts[sign] += 1
        print(size, "all offers", dict(counts), flush=True)


if __name__ == "__main__":
    run()
