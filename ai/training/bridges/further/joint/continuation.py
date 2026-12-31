"""Predict the actual follower at every eligible occurrence of an anchor in E."""

from __future__ import annotations

import argparse
import mmap
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.joint.align import DIR, MAINS, load
from ai.training.bridges.further.joint.propose import source, trials
from ai.training.bridges.further.joint.results import matched
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Books, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Pair
    from ai.training.bridges.tables import Side


def release(t: Index) -> None:
    """Drop resolved pages of the read-only mapped index between small batches."""
    for view in (t.text, t.positions):
        data = view.obj
        if (
            isinstance(data, mmap.mmap)
            and hasattr(data, "madvise")
            and hasattr(mmap, "MADV_DONTNEED")
        ):
            data.madvise(mmap.MADV_DONTNEED)


class Query(NamedTuple):
    """One anchor with its proposals and precise next-word counts."""

    word: str
    attempts: int
    first: int
    second: int
    vote: int


def summary(rows: list[Query]) -> str:
    """Include the word contributing the most hits on either side."""
    found = Counter()
    for r in rows:
        found["anchors"] += 1
        found["attempts"] += r.attempts
        found["first"] += r.first
        found["second"] += r.second
        found["hits_first"] += r.first > 0
        found["hits_second"] += r.second > 0
        found[
            "wins" if r.first > r.second else "losses" if r.first < r.second else "ties"
        ] += 1
        found["neighbors_twice"] += r.first + r.second + r.vote * (r.first - r.second)
    top = [max(((r[j], r.word) for r in rows), default=(0, "")) for j in (2, 3)]
    return f"{dict(found)} highest {top}"


class Corpus:
    """Keep proposals restricted to D, and check them against E only afterwards."""

    def __init__(self, t: Index) -> None:
        """Recover all earlier exposures and the limits of D."""
        self.t = t
        books = Books.find(t)
        self.start = books.starts[books.cut]
        self.end = books.starts[stops(t, books)[100]]
        self.history = (
            Cells(DIR, "a", Index(TATOEBA / "index")),
            Cells(DIR, "b", t),
            Cells(DIR, "d100", t),
        )
        self.e = Cells(DIR, "e100", t)
        self.old = {w for g in read() for w in g.words}

    def unseen(self, trial: Trial, side: Side) -> int:
        """Count, only for evaluation, possible new alphabetic followers of x."""
        x = trial.case.words[0]
        previous = self.old.union(trial.case.words)
        for cells in self.history:
            if x in cells.totals:
                previous.update(cells.side(x, 1))
        return sum(
            r.count for w, r in side.items() if w.isalpha() and w not in previous
        )

    def prefixes(
        self, trial: Trial, offers: list[tuple[Offer, Offer]]
    ) -> dict[int, Pair]:
        """Select both continuations using only D and the visible preceding token."""
        contexts: dict[tuple[int, int], dict[int, str]] = defaultdict(dict)
        t = self.t
        for pair in offers:
            for r in pair:
                donor = trial.case.words[r.donor]
                ends = t.witnesses(t.encode((donor, r.word)), 2)
                positions = [p for p in ends if self.start <= p < self.end]
                if len(positions) != r.count:
                    raise ValueError("Missing D witnesses")
                for p in positions:
                    prior = t.text[p - 2]
                    if prior:
                        contexts[(prior, r.books)].setdefault(r.donor, r.word)
        result = {}
        for (w, _), choices in sorted(contexts.items(), reverse=True):
            if len(choices) == 2:
                result.setdefault(w, (choices[1], choices[2]))
        return result

    def longer(
        self, trial: Trial, offers: list[tuple[Offer, Offer]]
    ) -> tuple[int, Query, Query]:
        """Look up only the prefixes with proposals, then read the next Mass."""
        x = trial.case.words[0]
        t = self.t
        one = [t.ids[r.word] for r in offers[0]]
        distinct = total = y = z = a = b = 0
        for w, (u, v) in self.prefixes(trial, offers).items():
            ends = t.witnesses([w, t.ids[x]], 2)
            follows = Counter(t.text[p + 1] for p in ends if p >= self.end)
            distinct += bool(follows)
            total += follows.total()
            y += follows[t.ids[u]]
            z += follows[t.ids[v]]
            a += follows[one[0]]
            b += follows[one[1]]
        vote = trial.votes["neighbors_b"]
        return distinct, Query(x, total, y, z, vote), Query(x, total, a, b, vote)


def count(side: Side, word: str) -> int:
    """Treat absence in E as no exact recovery."""
    return side[word].count if word in side else 0


def compare(c: Corpus, panel: str, tests: list[Trial]) -> None:
    """Keep identical eligibility for both donors on all visible prompts."""
    coverage = Counter()
    rows: dict[str, list[Query]] = defaultdict(list)
    for i, t in enumerate(tests):
        if i % 8 == 0:
            release(c.t)
        x = t.case.words[0]
        offers = list(matched(t, 1))
        n = c.e.totals[x]
        side = c.e.side(x, 1)
        unseen = c.unseen(t, side)
        coverage["total"] += n
        coverage["new"] += unseen
        if not offers:
            continue
        coverage["new_issued"] += unseen
        for label, items in (("first", offers[:1]), ("all", offers)):
            a, b = (sum(count(side, pair[i].word) for pair in items) for i in (0, 1))
            if a + b > unseen:
                raise ValueError("An offered follower violates the novelty screen")
            rows[label].append(Query(x, n, a, b, t.votes["neighbors_b"]))
        distinct, two, one = c.longer(t, offers)
        if two.attempts:
            coverage["prefixes"] += distinct
            rows["longer"].append(two)
            rows["same_first"].append(one)
    print(panel, "coverage", dict(coverage))
    for label, results in rows.items():
        print(panel, label, summary(results), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    table = Index(PG / "index")
    if args.prepare:
        anchors = {g.words[0] for name in MAINS for g in load(name)}
        source("e100", table, anchors)
    corpus = Corpus(table)
    data = trials()
    for name in MAINS:
        compare(corpus, name, [data[g] for g in load(name)])
