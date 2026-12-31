"""Measure later placements while giving each donor the same number of trials."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT
from ai.training.bridges.probe import Evidence, records
from ai.training.bridges.propose import apart, offers
from ai.training.bridges.sets import EDGES, ORDERS, STUDY, read
from ai.training.bridges.tables import SIGNS

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.bridges.probe import Records
    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Link, Words

type PairScores = dict[Link, Fraction]
type Methods = dict[str, PairScores]
type Winners = tuple[int, ...]


def best(scores: PairScores) -> Winners:
    """Prefer the pairing with the strongest weaker member and retain all ties."""
    values = [min(scores[a], scores[b]) for a, b in ORDERS]
    return tuple(k for k, value in enumerate(values) if value == max(values))


def transfers(name: str) -> list[Methods]:
    """Read comparisons that could be prepared before confirming any positions."""
    result: list[Methods] = [{} for _ in read(name)]
    with (OUT / f"{name}.pairs").open(encoding="utf-8") as f:
        names = next(f).split()[3:]
        for line in f:
            group, i, j, *marks = line.split()
            e = int(i), int(j)
            for method, value in zip(names, marks, strict=True):
                result[int(group)].setdefault(method, {})[e] = Fraction(value)
    return result


def partner(order: int, i: int) -> int:
    """Identify the recipient of a donor under a pairing."""
    for a, b in ORDERS[order]:
        if a == i:
            return b
        if b == i:
            return a
    raise ValueError("Invalid donor")


def edge(i: int, j: int) -> Link:
    """Convert a directed transfer into an unordered comparison."""
    return min(i, j), max(i, j)


def close(g: Words, items: Sequence[Offer], source: Records) -> PairScores:
    """Count direct occurrences at offsets two or three for a proposed transfer."""
    result: Counter[Link] = Counter()
    for f in items:
        for j, x in enumerate(g.words):
            if j != f.donor and source.get((x, f.word, f.sign), Evidence()).nearby():
                result[edge(f.donor, j)] += 1
    return {e: Fraction(result[e]) for e in EDGES}


def credit(winners: Winners, success: Sequence[int]) -> Fraction:
    """Apply fractional credit for ties in the chosen pairing."""
    return Fraction(sum(success[i] for i in winners), len(winners))


class Confirmation(NamedTuple):
    """One offer and what eventually appeared in the books."""

    case: Offer
    seen: list[Evidence]
    reverse: list[Evidence]

    def counts(self, kind: str) -> list[int]:
        """Return one confirmation decision for each of the three pairings."""
        if kind == "reverse":
            return [int(r.books >= 2) for r in self.reverse]
        minimum = 1 if kind == "once" else 2
        return [int(r.books >= minimum) for r in self.seen]


class Test(NamedTuple):
    """One set of four words with every possible recipient checked."""

    number: int
    group: Words
    predictions: dict[str, Winners]
    later: list[Confirmation]

    def scores(self, kind: str = "twice") -> list[int]:
        """Count successes under each complete pairing."""
        return (
            [
                sum(col)
                for col in zip(*(t.counts(kind) for t in self.later), strict=True)
            ]
            if self.later
            else [0, 0, 0]
        )

    def restrict(self, k: int) -> Test:
        """Limit the number of offers without reranking the comparisons."""
        return self._replace(later=[r for r in self.later if r.case.rank <= k])


class Experiment(NamedTuple):
    """Read source counts and confirmations from independent files."""

    a: Records
    b: Records
    c: Records

    @classmethod
    def open(cls) -> Experiment:
        """Open the three local probes."""
        return cls(records("a"), records("b"), records("c"))

    def verify(self, g: Words, f: Offer) -> Confirmation:
        """Prevent a training occurrence from entering as an inferred position."""
        result = []
        reverse = []
        for order in range(3):
            x = g.words[partner(order, f.donor)]
            k = x, f.word, f.sign
            if self.a.get(k, Evidence()).count or self.b[k].count:
                raise ValueError("Position was already observed")
            result.append(self.c[k])
            reverse.append(self.c[(x, f.word, -f.sign)])
        return Confirmation(f, result, reverse)

    def trials(self, name: str, sign: int) -> list[Test]:
        """Rank all methods on the same sets with a unique narrow judgment."""
        grouped: dict[int, list[Offer]] = defaultdict(list)
        for f in offers(name):
            if f.sign == sign:
                grouped[f.group].append(f)
        result = []
        for i, (g, values) in enumerate(zip(read(name), transfers(name), strict=True)):
            if g.winner < 0:
                continue
            items = grouped[i]
            values["near_a"] = close(g, items, self.a)
            values["near_b"] = close(g, items, self.b)
            predicted = {m: best(v) for m, v in values.items()}
            if predicted["narrow"] != (g.winner,):
                raise ValueError("Changed assignment")
            predicted["crossed"] = tuple(j for j in range(3) if j != g.winner)
            predicted["uniform"] = (0, 1, 2)
            result.append(Test(i, g, predicted, [self.verify(g, f) for f in items]))
        return result


def summary(data: Iterable[Test], kind: str = "twice") -> dict[str, Fraction]:
    """Calculate totals, separately tracking donor and group denominators."""
    result: dict[str, Fraction] = defaultdict(Fraction)
    for t in data:
        v = t.scores(kind)
        result["sets"] += 1
        result["donors"] += sum(q.case.rank == 1 for q in t.later)
        result["attempts"] += len(t.later)
        for name, winners in t.predictions.items():
            result[name] += credit(winners, v)
        delta = 3 * v[t.group.winner] - sum(v)
        result["won" if delta > 0 else "lost" if delta < 0 else "tied"] += 1
        result["maximum"] += max(v)
    return dict(result)


def present(stats: dict[str, Fraction], *, full: bool = False) -> str:
    """Round only after counting all tie outcomes."""
    main = (
        "sets",
        "donors",
        "attempts",
        "narrow",
        "crossed",
        "won",
        "tied",
        "lost",
        "neighbors_b",
        "near_b",
    )
    return " ".join(
        f"{k}={float(stats.get(k, 0)):.2f}".removesuffix(".00")
        for k in (stats if full else main)
    )


def report(name: str, d: int, exper: Experiment) -> None:
    """Reproduce the planned comparisons on all available groups."""
    data = exper.trials(name, d)
    print(name, d, present(summary(data), full=True))
    print("first", present(summary(t.restrict(1) for t in data)))
    print("once", present(summary(data, "once")))
    print("reverse", present(summary(data, "reverse")))
    print("distinct", present(summary(t for t in data if apart(t.group)), full=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=STUDY, nargs="+", default=STUDY)
    args = parser.parse_args()
    study = Experiment.open()
    for panel in args.panel:
        for sign in reversed(SIGNS):
            report(panel, sign, study)
