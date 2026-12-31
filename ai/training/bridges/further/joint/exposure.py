"""Compare the same offers when both recipients get exactly as many positions."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.further.joint.align import MAINS, load
from ai.training.bridges.further.joint.checks import summary
from ai.training.bridges.further.joint.confirm import records
from ai.training.bridges.further.joint.continuation import release
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.further.joint.results import score, show
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.probe import Evidence
from ai.training.bridges.tables import PG, SIGNS, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.further.joint.results import Result
    from ai.training.bridges.probe import Records
    from ai.training.bridges.propose import Offer

SAMPLES = ("all", "first", "last", "book_first", "book_last")


class Uses(NamedTuple):
    """Every position of one candidate and the ranks belonging to each book."""

    word: str
    positions: list[int]
    books: dict[int, range]


def collect(word: str, positions: Iterable[int], starts: list[int]) -> Uses:
    """Sort later positions by actual book order, including paragraph endings."""
    places = sorted(p for p in positions if p >= starts[0])
    ranges = {}
    i = 0
    while i < len(places):
        book = bisect_right(starts, places[i]) - 1
        end = bisect_left(places, starts[book + 1], i + 1)
        ranges[book] = range(i, end)
        i = end
    return Uses(word, places, ranges)


class Margin(NamedTuple):
    """Use the smaller count overall or separately inside each book."""

    total: int
    shared: dict[int, int]

    @classmethod
    def between(cls, a: Uses, b: Uses) -> Margin:
        """Never pool unmatched positions from different books for the local check."""
        return cls(
            min(len(a.positions), len(b.positions)),
            {
                i: min(len(a.books[i]), len(b.books[i]))
                for i in a.books.keys() & b.books.keys()
            },
        )

    def retain(
        self, uses: Uses, starts: list[int], hits: Iterable[int]
    ) -> Counter[str]:
        """Count distinct books supporting the offer after each restriction."""
        found: dict[str, set[int]] = defaultdict(set)
        places = uses.positions
        for p in hits:
            j = bisect_left(places, p)
            if j >= len(places) or places[j] != p:
                raise ValueError("Unknown position in E")
            i = bisect_right(starts, p) - 1
            book = uses.books[i]
            if j not in book:
                raise ValueError("Wrong book for this use")
            found["all"].add(i)
            if j < self.total:
                found["first"].add(i)
            if len(places) - j <= self.total:
                found["last"].add(i)
            count = self.shared.get(i, 0)
            if j - book.start < count:
                found["book_first"].add(i)
            if book.stop - j <= count:
                found["book_last"].add(i)
        return Counter({k: len(v) for k, v in found.items()})

    def available(self, uses: Uses) -> set[str]:
        """Identify samples with two separate books in which to witness a position."""
        result = set()
        if len(uses.books) >= 2:
            result.add("all")
            if self.total > len(uses.books[min(uses.books)]):
                result.add("first")
            if self.total > len(uses.books[max(uses.books)]):
                result.add("last")
        if len(self.shared) >= 2:
            result.update(("book_first", "book_last"))
        return result


class Confirmation(NamedTuple):
    """Fixed D positions and an independent lookup of the later uses."""

    evidence: Records
    table: Index
    starts: list[int]

    def uses(self, word: str) -> Uses:
        """Take all E uses of the exact candidate Mass."""
        return collect(
            word, self.table.witnesses([self.table.ids[word]], 1), self.starts
        )

    def confirm(self, u: Uses, m: Margin, offer: Offer) -> Counter[str]:
        """Check the unscreened count and books against the independent probe."""
        w, r, d = u.word, offer.word, offer.sign
        pair = (w, r) if d == 1 else (r, w)
        ends = self.table.witnesses(self.table.encode(pair), 2)
        found = m.retain(u, self.starts, (p - int(d == 1) for p in ends))
        earlier = self.evidence.get((w, r, d), Evidence())
        if len(ends) != earlier.count or found["all"] != earlier.books:
            raise ValueError("The unscreened counts differ")
        return found

    def compare(self, data: list[Trial], panel: str) -> None:
        """Retain all original offers, even after losing every usable position."""
        coverage: dict[int, Counter[str]] = defaultdict(Counter)
        results: dict[tuple[int, str], list[Result]] = defaultdict(list)
        for i, t in enumerate(data):
            if i % 8 == 0:
                release(self.table)
            offered = [r for r in t.offers if r.donor == 0]
            if not offered:
                continue
            a, b = (self.uses(w) for w in t.case.words[1:])
            m = Margin.between(a, b)
            possible = m.available(a) & m.available(b)
            for d in SIGNS:
                both = [
                    (self.confirm(a, m, r), self.confirm(b, m, r))
                    for r in offered
                    if r.sign == d
                ]
                if not both:
                    continue
                counts = coverage[d]
                counts["y"] += len(a.positions)
                counts["z"] += len(b.positions)
                counts["same_total"] += m.total
                counts["same_books"] += sum(m.shared.values())
                counts.update(possible)
                for name in SAMPLES:
                    successes = [(u[name] >= 2, v[name] >= 2) for u, v in both]
                    results[(d, name)].append(score(t, successes))
        for d in reversed(SIGNS):
            print(panel, d, "exposure", sorted(coverage[d].items()))
            for name in SAMPLES:
                rows = results[(d, name)]
                print(panel, d, name, show(rows))
                print(
                    panel,
                    d,
                    name,
                    "common_b",
                    *(
                        summary([r for r in rows if r.trial.votes["common_b"] == c])
                        for c in (1, -1, 0)
                    ),
                )


if __name__ == "__main__":
    t = Index(PG / "index")
    books = Books.find(t)
    evidence = Confirmation(records(), t, books.starts[stops(t, books)[100] :])
    by_group = trials()
    for panel in MAINS:
        evidence.compare([by_group[g] for g in load(panel)], panel)
