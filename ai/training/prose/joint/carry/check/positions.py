"""Count distinct physical questions about a first additional return."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from .outcomes import decisions
from .score import MARKED, Author, Pair
from .sites import Corpus, table

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .outcomes import Decision
    from .score import Reading


class Point(NamedTuple):
    """The same positional claim in the two aligned texts."""

    method: str
    request: int
    article: int
    source: int
    u: int
    p: int
    v: int
    q: int
    x: int
    y: int
    target: int
    groups: tuple[str, ...]


class Placement(NamedTuple):
    """The chosen donor and distance from the new cut."""

    site: int
    y: int
    k: int


class Aligned:
    """Read only already filed claims, checking their physical coordinates."""

    def __init__(self, a: Author) -> None:
        """Locate article boundaries in the training text."""
        self.author = a
        base = a.c.base
        index = base / "links" / "index"
        self.train = table(index / "text")
        self.bounds = table(index / "starts")
        self.pages = table(base / "prose" / "train" / "pages")

    def point(
        self,
        r: Reading,
        method: str,
        place: Placement,
        *,
        prior: bool,
        support: str = "",
    ) -> Point:
        """Recover the original pair of positions and the corresponding return."""
        site, y, k = place
        u = r.p - r.extra - r.d
        p = r.p + k
        v = site + 1 - r.d
        q = site + 1 + r.extra + k
        t = self.author.c.text
        row = bisect_right(self.bounds, v) - 1
        if p - u != q - v or (t[u], self.train[v], self.train[q]) != (r.x, y, y):
            raise ValueError("Inconsistent positions")
        if q >= self.bounds[row + 1] - 1 or k > r.left:
            raise ValueError("Beyond End")
        labels = ["all", "inside" if k + r.extra < 6 else "outside"]
        if "clear" in r.groups:
            labels.append("clear")
        if self.author.letters[t[p]]:
            labels.append("author_letters")
        if self.author.letters[r.x] and self.author.letters[y]:
            labels.append("letters")
        if r.same:
            labels.append("initial")
        if prior:
            labels.append("prior")
        if support:
            labels.append(support)
        return Point(
            method,
            r.i,
            r.page,
            self.pages[row],
            u,
            p,
            v,
            q,
            r.x,
            y,
            t[p],
            tuple(labels),
        )

    def collect(self) -> Iterator[Point]:
        """Join the original marks with the main complementary test only."""
        further: dict[int, Decision] = {
            c.claim.request: c
            for c in decisions(self.author)
            if (c.claim.donor, c.claim.interval, c.claim.view)
            == ("donor", "outside", "raw")
            and c.target is not None
        }
        for r in self.author.read():
            for method in MARKED:
                vote = r.votes[method]
                if not vote.marks:
                    continue
                k = (vote.marks & -vote.marks).bit_length() - 1
                if k <= r.left:
                    prior = r.same and vote.words[:k] == r.truth[:k]
                    yield self.point(
                        r, method, Placement(vote.site, vote.y, k), prior=prior
                    )
            d = further.pop(r.i, None)
            if d:
                c = d.claim
                point = self.point(
                    r,
                    "further",
                    Placement(c.p, c.y, c.k - c.extra),
                    prior=d.prior,
                    support=c.category(1),
                )
                if point.target != d.target or point.x != c.x:
                    raise ValueError("Different target position")
                yield point
        if further:
            raise ValueError("Missing proposals")


def selections(items: list[Point]) -> Iterator[tuple[str, list[Point]]]:
    """Choose openings by addresses alone, keeping request order within each set."""
    yield "all", items
    for name, addresses in (
        ("first_p", (t.p for t in items)),
        ("first_up", ((t.u, t.p) for t in items)),
        ("first_q", (t.q for t in items)),
        ("first_vq", ((t.v, t.q) for t in items)),
    ):
        seen = set()
        output = []
        for t, address in zip(items, addresses, strict=True):
            if address not in seen:
                seen.add(address)
                output.append(t)
        yield name, output
    last = {t.p: t for t in items}
    yield "last_p", [t for t in items if t == last[t.p]]


def changes(items: list[Point]) -> list[int]:
    """Compare the first and last X for each target addressed more than once."""
    first: dict[int, Point] = {}
    last = {t.p: t for t in items}
    pair = Pair()
    for t in items:
        z = last[t.p]
        if t.p in first or z == t:
            continue
        first[t.p] = t
        if z.target != t.target or z.article != t.article:
            raise ValueError("Changed author at an identical position")
        pair.add(
            t.article, old=t.x == t.target, new=z.x == z.target, changed=t.x != z.x
        )
    return pair.counts()


class Totals:
    """Distinct article and placement counts with one paired measure."""

    def __init__(self) -> None:
        """Track the concentration of requests at each position."""
        self.paired = Pair()
        self.end = 0
        self.sources: set[int] = set()
        self.up: set[tuple[int, int]] = set()
        self.vq: set[tuple[int, int]] = set()
        self.p: Counter[int] = Counter()
        self.q: Counter[int] = Counter()

    def add(self, t: Point) -> None:
        """Keep both target spellings and the addresses associated with them."""
        self.sources.add(t.source)
        self.up.add((t.u, t.p))
        self.vq.add((t.v, t.q))
        self.p[t.p] += 1
        self.q[t.q] += 1
        self.end += t.target == 0
        self.paired.add(
            t.article, old=t.target == t.y, new=t.target == t.x, changed=True
        )

    def counts(self) -> list[int]:
        """Return denominators before the individual author hits."""
        return [
            len(self.sources),
            len(self.p),
            len(self.up),
            len(self.q),
            len(self.vq),
            max(self.p.values()),
            max(self.q.values()),
            self.end,
            *self.paired.counts(),
        ]


def process(c: Corpus) -> None:
    """Compare all marked requests with each of the distinct-position controls."""
    aligned = Aligned(Author(c))
    rows: dict[str, list[Point]] = defaultdict(list)
    for t in aligned.collect():
        rows[t.method].append(t)
    with (
        (c.work / "positions.tsv").open("w", encoding="utf-8", newline="") as f,
        (c.work / "changes.tsv").open("w", encoding="utf-8", newline="") as g,
    ):
        counts = csv.writer(f, delimiter="\t", lineterminator="\n")
        pairs = csv.writer(g, delimiter="\t", lineterminator="\n")
        tails = ["gain", "loss", "up", "down", "max", "min"]
        counts.writerow(
            [
                "method",
                "selection",
                "group",
                "sources",
                "p",
                "up_pairs",
                "q",
                "vq_pairs",
                "most_p",
                "most_q",
                "end",
                "n",
                "pages",
                "changed",
                "y",
                "x",
                *tails,
            ]
        )
        pairs.writerow(
            ["method", "p_repeated", "pages", "changed", "first_x", "last_x", *tails]
        )
        for name, items in sorted(rows.items()):
            pairs.writerow([name, *changes(items)])
            for method, subset in selections(items):
                by_label: dict[str, Totals] = defaultdict(Totals)
                for t in subset:
                    for group in t.groups:
                        by_label[group].add(t)
                for group, ts in sorted(by_label.items()):
                    counts.writerow([name, method, group, *ts.counts()])
                if method in {"all", "first_p", "first_q"}:
                    print(name, method, *by_label["all"].counts())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    process(Corpus(parser.parse_args().name))
