"""Identify a changing position and compare its possible occupants in books."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.interiors.run import sample
from ai.training.parallel.align import anchors, winners
from ai.training.parallel.revision.blocks import examples, project, rank
from ai.training.parallel.revision.choose import narrow, overlap
from ai.training.parallel.revision.panel import HERE, Trial, read
from ai.training.parallel.revision.regroup import report

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.blocks import Example
    from ai.training.parallel.revision.panel import Case


class Signal(NamedTuple):
    """Three possible occupants of the same identified position."""

    first: str
    second: str
    new: str


def correspondences(a: Row, b: Row) -> dict[int, int]:
    """Retain fixed Masses and every column inside equal-width changes."""
    fixed = anchors(a, b)
    result = dict(fixed)
    start = end = 0
    for i, j in (*fixed, (len(a), len(b))):
        if i - start == j - end:
            result.update((start + k, end + k) for k in range(i - start))
        start, end = i + 1, j + 1
    return result


def changed(a: Row, b: Row, c: Row) -> Iterator[tuple[int, int, int]]:
    """Require all three pairwise positions to agree before using the change."""
    old = correspondences(a, b)
    first = correspondences(a, c)
    second = correspondences(b, c)
    for i, j in old.items():
        if a[i] != b[j] and i in first and second.get(j) == first[i]:
            yield i, j, first[i]


def aligned(x: Row, y: Row, a: int, b: int) -> int:
    """Count matching signed positions on either side of the proposed origin."""
    return sum(
        u == v
        for old, new in ((x[:a][::-1], y[:b][::-1]), (x[a + 1 :], y[b + 1 :]))
        for u, v in zip(old, new, strict=False)
    )


def locate(x: Example, y: Example) -> list[Signal]:
    """Try the latest changed non-report word, requiring the strongest geometry."""
    current = x.current
    for a, b, c in zip(x.past[::-1], y.past[::-1], current[::-1], strict=False):
        results = {}
        for i, j, k in changed(a, b, c):
            u, v, w = a[i], b[j], c[k]
            if (
                not all(z.isalpha() for z in (u, v, w))
                or u in x.visible + x.ending
                or v in y.visible + y.ending
                or w in x.prefix
            ):
                continue
            score = min(aligned(a, b, i, j), aligned(a, c, i, k), aligned(b, c, j, k))
            if score:
                key = Signal(u.casefold(), v.casefold(), w.casefold())
                results[key] = max(score, results.get(key, 0))
        if results:
            return sorted(q for q, n in results.items() if n == max(results.values()))
    return []


class Positions(NamedTuple):
    """Two observed signs and the corresponding whole flanks."""

    side: Counter[tuple[int, int]]
    both: Counter[tuple[int, int]]


type Intervals = Counter[tuple[int, ...]]
type Result = dict[str, Fraction | int]


def shared(a: Counter[tuple[int, int]], b: Counter[tuple[int, int]]) -> Fraction:
    """Count shared positions up to the smaller share of observations."""
    x, y = a.total(), b.total()
    if not x or not y:
        return Fraction()
    return Fraction(sum(min(a[z] * y, b[z] * x) for z in a.keys() & b.keys()), x * y)


class Collection:
    """Observe positions in a case-folded English index."""

    def __init__(self, path: Path) -> None:
        """Look up only the Masses occurring in a request."""
        self.table = Index(path)
        self.positions = lru_cache(maxsize=96)(self._positions)
        self.intervals = lru_cache(maxsize=512)(self._intervals)
        self.frames = narrow()
        self.comparison = lru_cache(maxsize=512)(self._comparison)

    def _positions(self, x: int) -> Positions:
        side: Counter[tuple[int, int]] = Counter()
        both: Counter[tuple[int, int]] = Counter()
        text = self.table.text
        for p in sample(self.table.witnesses([x], 1), 100_000):
            side[(-1, text[p - 1])] += 1
            side[(1, text[p + 1])] += 1
            both[(text[p - 1], text[p + 1])] += 1
        return Positions(side, both)

    def _intervals(self, x: int, y: int) -> Intervals:
        """Retain words and direction together between two identified Masses."""
        result: Intervals = Counter()
        t = self.table
        text = t.text
        first = t.frequency(x) <= t.frequency(y)
        origin, other = (x, y) if first else (y, x)
        for p in sample(t.witnesses([origin], 1), 100_000):
            for d in (-1, 1):
                for step in range(1, 7):
                    j = p + step * d
                    if not text[j]:
                        break
                    if step >= 2 and text[j] == other:
                        a, b = sorted((p, j))
                        sign = d if first else -d
                        result[(sign, *text[a + 1 : b])] += 1
        return result

    def _comparison(self, s: Signal) -> Result:
        """Find evidence for rewriting the first demonstrated position."""
        a, b, z = self.table.encode(s)
        prior, current = self.positions(a), self.positions(z)
        before = self.intervals(a, b)
        after = self.intervals(z, b)
        pair = self.intervals(a, z)
        scale = max(1, min(100_000, self.table.frequency(a)))
        return {
            "letters": overlap(s.first, s.new),
            "frames": self.frames.get((min(s.first, s.new), max(s.first, s.new)), 0),
            "neighbors": shared(prior.side, current.side),
            "flanks": shared(prior.both, current.both),
            "together": Fraction(pair.total(), scale),
            "opposite": Fraction(
                after.total(), max(1, min(100_000, self.table.frequency(b)))
            ),
            "intervals": (before & after).total(),
            "interval_types": len(before.keys() & after.keys()),
        }

    def margins(self, s: Signal) -> Result:
        """Compare the two assignments while keeping every Mass fixed."""
        first = self.comparison(s)
        second = self.comparison(Signal(s.second, s.first, s.new))
        return {k: v - second[k] for k, v in first.items()}


RULES = (
    "letters",
    "frames",
    "neighbors",
    "flanks",
    "together",
    "opposite",
    "intervals",
    "interval_types",
)


def propose(
    text: str, corpus: Collection, *, trace: bool = False
) -> tuple[dict[str, list[Row]], list[Row]]:
    """Settle ties between two reports from other uses of their altered Masses."""
    records = examples(text)
    possible = [project(r, separate=False) for r in records]
    scores = [rank(r)["whole"] for r in records]
    top = [i for i, n in enumerate(scores) if n == max(scores)]
    selected = winners([possible[i] for i in top])
    results = dict.fromkeys(("whole", "identity", *RULES), selected)
    if len(top) != 2:
        return results, possible
    a, b = top
    signals = locate(records[a], records[b])
    if trace:
        print("positions", signals)
    same = sum((s.new == s.first) - (s.new == s.second) for s in signals)
    if same:
        for key in ("identity", *RULES):
            results[key] = [possible[a if same > 0 else b]]
        return results, possible
    votes: Counter[str] = Counter()
    for s in signals:
        row = corpus.margins(s)
        for name, diff in row.items():
            votes[name] += (diff > 0) - (diff < 0)
    for name, d in votes.items():
        if d:
            results[name] = [possible[a if d > 0 else b]]
    if trace:
        print("votes", dict(votes))
    return results, possible


def evaluate(case: Case, corpus: Collection, *, trace: bool = False) -> Trial:
    """Keep the correct answer out of inference."""
    if trace:
        print(case.name)
    results, words = propose(case.text, corpus, trace=trace)
    if trace:
        print(
            "correct",
            [name for name, answers in results.items() if answers == [case.answer]],
        )
    return Trial(results, case.answer, case.answer in words)


def main() -> None:
    """Try English witnesses on the two altered-wording panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--corpus", choices=("pg19", "wiki", "tatoeba"), default="pg19")
    parser.add_argument("paths", type=Path, nargs="*")
    args = parser.parse_args()
    source = Collection(ROOT / args.corpus / "index")
    tests = []
    for path in args.paths or [HERE / "wording_a.tsv", HERE / "wording_b.tsv"]:
        trials = [
            (
                evaluate(a, source, trace=args.trace),
                evaluate(b, source, trace=args.trace),
            )
            for a, b in read(path)
        ]
        report(path.stem, trials)
        tests.extend(trials)
    report("total", tests)


if __name__ == "__main__":
    main()
