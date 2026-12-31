"""Borrow signed positions from one of three words sharing an entire frame."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.sets import EDGES, STUDY, cover, read
from ai.training.bridges.tables import PG, SIGNS, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.sets import Link, Pair, Words
    from ai.training.bridges.tables import Observation, Side


class Offer(NamedTuple):
    """A signed position that a single word in the set has occupied in B."""

    group: int
    sign: int
    donor: int
    rank: int
    word: str
    count: int
    books: int
    first: int


def offers(panel: str) -> list[Offer]:
    """Read all proposals, before any assignment to recipients."""
    result = []
    with (OUT / f"{panel}.offers").open(encoding="utf-8") as lines:
        for line in lines:
            g, sign, i, k, w, n, b, p = line.split()
            result.append(
                Offer(int(g), int(sign), int(i), int(k), w, int(n), int(b), int(p))
            )
    return result


class Profile(NamedTuple):
    """All four rows of a position table at both signed offsets."""

    totals: list[int]
    sides: dict[int, list[Side]]

    @classmethod
    def for_words(cls, c: Cells, g: Words) -> Profile:
        """Read the two signs independently."""
        return cls(
            [c.totals[w] for w in g.words],
            {d: [c.side(w, d) for w in g.words] for d in SIGNS},
        )

    def shared(self, i: int, j: int, *, opposite: bool = False) -> Fraction:
        """Sum the smaller share in each corresponding column."""
        total = 0
        a, b = self.totals[i], self.totals[j]
        for sign in SIGNS:
            x = self.sides[sign][i]
            y = self.sides[-sign if opposite else sign][j]
            total += sum(
                min(x[k].count * b, y[k].count * a) for k in x.keys() & y.keys()
            )
        return Fraction(total, 2 * a * b)

    def size(self, i: int, j: int) -> Fraction:
        """Compare raw exposure in this corpus."""
        a, b = sorted((self.totals[i], self.totals[j]))
        return Fraction(a, b)


def transfer(n: int, g: Words, a: Profile, b: Profile) -> Iterator[Offer]:
    """Keep the opportunity and support of each donor fixed across recipients."""
    for d in SIGNS:
        blocked = set(g.words).union(*a.sides[d])
        seen: Counter[str] = Counter(
            chain.from_iterable(side.keys() for side in b.sides[d])
        )
        for i, side in enumerate(b.sides[d]):
            good = [
                (w, row)
                for w, row in side.items()
                if row.books >= 2 and seen[w] == 1 and w not in blocked and w.isalpha()
            ]
            good.sort(key=priority)
            for rank, (w, row) in enumerate(good[:5], 1):
                yield Offer(n, d, i, rank, w, *row)


def priority(item: tuple[str, Observation]) -> tuple[int, int]:
    """Prefer spread across books and break ties by earliest position."""
    return -item[1].books, item[1].first


def letters(x: str, y: str) -> int:
    """Count the largest number of letters that can align in the same order."""
    row = [0] * (len(y) + 1)
    for u in x:
        last = row
        row = [0]
        for j, v in enumerate(y):
            row.append(max(row[-1], last[j + 1], last[j] + int(u == v)))
    return row[-1]


def apart(g: Words) -> bool:
    """Detect sets where no pairing can reuse an edge or embed a whole spelling."""
    for i, j in EDGES:
        x, y = g.words[i], g.words[j]
        same = letters(x, y)
        if (
            x[:3] == y[:3]
            or x[-3:] == y[-3:]
            or same == min(len(x), len(y))
            or same >= max(len(x), len(y)) - 1
        ):
            return False
    return True


def narrow_counts() -> dict[Pair, int]:
    """Read only the exchanges from narrow frames in A."""
    result = {}
    with (OUT / "narrow.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            x, y, c = line.split()
            result[(x, y)] = int(c)
    return result


def scores(
    g: Words, e: Link, a: Profile, b: Profile, counts: dict[Pair, int]
) -> dict[str, Fraction]:
    """Compare evidence for this pair without seeing any outcomes."""
    i, j = e
    x, y = g.words[i], g.words[j]
    c = counts.get((x, y), 0)
    return {
        "narrow": cover(c, a.totals[i] + a.totals[j]),
        "raw": Fraction(c),
        "letters": Fraction(2 * letters(x, y), len(x) + len(y)),
        "size_a": a.size(i, j),
        "size_b": b.size(i, j),
        "neighbors_a": a.shared(i, j),
        "neighbors_b": b.shared(i, j),
        "reflected_b": b.shared(i, j, opposite=True),
    }


def build(panel: str, left: Cells, right: Cells) -> None:
    """Write decisions and witnesses independently of the confirmation books."""
    counts = narrow_counts()
    groups = read(panel)
    cases: Counter[int] = Counter()
    distinct = 0
    with (
        (OUT / f"{panel}.offers").open("w", encoding="utf-8") as proposals,
        (OUT / f"{panel}.pairs").open("w", encoding="utf-8") as ranked,
    ):
        for n, g in enumerate(groups):
            a = Profile.for_words(left, g)
            b = Profile.for_words(right, g)
            distinct += apart(g)
            for trial in transfer(n, g, a, b):
                cases[trial.sign] += 1
                proposals.write("\t".join(map(str, trial)) + "\n")
            for e in EDGES:
                info = scores(g, e, a, b, counts)
                if n == 0 and e == EDGES[0]:
                    ranked.write("set\ti\tj\t" + "\t".join(info) + "\n")
                ranked.write("\t".join(map(str, (n, *e, *info.values()))) + "\n")
    print(panel, len(groups), distinct, dict(cases), flush=True)


if __name__ == "__main__":
    left_table = Cells(OUT, "a", Index(TATOEBA / "index"))
    right_table = Cells(OUT, "b", Index(PG / "index"))
    for name in STUDY:
        build(name, left_table, right_table)
