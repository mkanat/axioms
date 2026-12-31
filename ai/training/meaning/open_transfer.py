"""Find source Masses directly in the corpus and propose new frames."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from sys import intern
from typing import TYPE_CHECKING

from .run import coverage, generator, probes, sentences
from .transfer import combinations_by_count

if TYPE_CHECKING:
    from random import Random

    from .run import Column
    from .transfer import Frame

type Ranking = list[tuple[Fraction, int]]
K = 32
SOURCES = ["brown", "books"]


def offer(ranking: Ranking, candidate: int, shared: int, union: int) -> None:
    """Keep the three greatest positive fractions and every tie for third."""
    if len(ranking) >= 3:
        bound = ranking[2][0]
        if shared * bound.denominator < union * bound.numerator:
            return
    ranking.append((Fraction(shared, union), candidate))
    ranking.sort(reverse=True)
    while len(ranking) > 3 and ranking[-1][0] < ranking[2][0]:
        ranking.pop()


def nearest[T](
    rows: list[Counter[T]], use_counts: list[int], k: int
) -> tuple[list[list[int]], list[list[int]]]:
    """Compare all pairs with a shared column, in full and at equal counts."""
    ordinary: list[Ranking] = [[] for _ in rows]
    balanced: list[Ranking] = [[] for _ in rows]
    # Each column records the earlier rows and their exact subset counts.
    through: defaultdict[T, list[tuple[int, int]]] = defaultdict(list)
    totals: list[int] = []
    sizes: list[int] = []
    for i, row in enumerate(rows):
        total, support = coverage(use_counts[i], row, k)
        totals.append(total)
        sizes.append(sum(support.values()))
        shared = [0] * i
        pairs = [0] * i
        for column, h in support.items():
            previous = through[column]
            for j, g in previous:
                shared[j] += 1
                pairs[j] += h * g
            previous.append((i, h))
        for j, n in enumerate(shared):
            if n:
                union = len(row) + len(rows[j]) - n
                offer(ordinary[i], j, n, union)
                offer(ordinary[j], i, n, union)
                all_pairs = sizes[i] * totals[j] + sizes[j] * total - pairs[j]
                offer(balanced[i], j, pairs[j], all_pairs)
                offer(balanced[j], i, pairs[j], all_pairs)
    return [[j for _, j in rank] for rank in ordinary], [
        [j for _, j in rank] for rank in balanced
    ]


@dataclass
class Evidence:
    """Training observations around all eligible target and source Masses."""

    words: list[str]
    counts: list[int]
    adjacent: list[Counter[Column]]
    frames: list[Counter[Frame]]
    witnessed: set[Frame]


def read() -> Evidence:
    """Count alphabetic candidate words and preserve punctuation as origins."""
    freq = Counter(
        w
        for line in sentences(SOURCES, "train")
        for w in line.casefold().split()
        if w.isalpha()
    )
    words = sorted(w for w, n in freq.items() if n >= K)
    index = {w: i for i, w in enumerate(words)}
    adjacent: list[Counter[Column]] = [Counter() for _ in words]
    frames: list[Counter[Frame]] = [Counter() for _ in words]
    witnessed: set[Frame] = set()
    for line in sentences(SOURCES, "train"):
        tokens = [intern(w) for w in line.casefold().split()]
        for at, word in enumerate(tokens):
            i = index.get(word)
            if 0 < at < len(tokens) - 1:
                f = tokens[at - 1], tokens[at + 1]
                witnessed.add(f)
                if i is not None:
                    frames[i][f] += 1
            if i is not None:
                if at:
                    adjacent[i][(tokens[at - 1], 1)] += 1
                if at + 1 < len(tokens):
                    adjacent[i][(tokens[at + 1], -1)] += 1
    return Evidence(words, [freq[w] for w in words], adjacent, frames, witnessed)


def held(split: str) -> defaultdict[str, set[Frame]]:
    """Keep all exact frames for verification only."""
    seen: defaultdict[str, set[Frame]] = defaultdict(set)
    for line in sentences(SOURCES, split):
        tokens = line.casefold().split()
        for left, word, right in zip(
            tokens[:-2], tokens[1:-1], tokens[2:], strict=True
        ):
            seen[word].add((left, right))
    return seen


class Matched:
    """Replace each inferred source with a word of similar occurrence count."""

    def __init__(self, counts: list[int]):
        """Group source indices by occurrence count."""
        self.counts = counts
        buckets: defaultdict[int, list[int]] = defaultdict(list)
        for i, n in enumerate(counts):
            buckets[n].append(i)
        self.buckets = buckets
        self.by_distance = {
            n: sorted(buckets, key=lambda m, n=n: (abs(n - m), m)) for n in buckets
        }

    def replace(self, i: int, sources: list[int], rng: Random) -> list[int]:
        """Sample distinct control words excluding the target and actual witnesses."""
        unavailable = {i, *sources}
        replacement: list[int] = []
        for j in sources:
            for n in self.by_distance[self.counts[j]]:
                choices = [w for w in self.buckets[n] if w not in unavailable]
                if choices:
                    choice = rng.choice(choices)
                    unavailable.add(choice)
                    replacement.append(choice)
                    break
        if len(replacement) != len(sources):
            raise ValueError("Too few words for a matched control.")
        return replacement


def credit(chosen: set[Frame], observed: set[Frame]) -> Fraction:
    """Share credit over all tied choices. Abstention earns zero."""
    return Fraction(len(chosen & observed), len(chosen) or 1)


@dataclass
class Result:
    """Compare all methods to the same target-only predictions."""

    available: int = 0
    dev: Fraction = Fraction()
    test: Fraction = Fraction()
    improved: int = 0
    worsened: int = 0
    alphabetic: Fraction = Fraction()
    lexical_hits: Fraction = Fraction()

    def add(
        self, top: set[Frame], base: set[Frame], dev: set[Frame], test: set[Frame]
    ) -> None:
        """Fall back to the target's own best pair if a restriction yields none."""
        self.available += bool(top)
        choice = top or base
        self.dev += credit(choice, dev)
        words = {f for f in choice if f[0].isalpha() and f[1].isalpha()}
        self.alphabetic += Fraction(len(words), len(choice) or 1)
        self.lexical_hits += Fraction(len(words & test), len(choice) or 1)
        value = credit(choice, test)
        self.test += value
        prior = credit(base, test)
        self.improved += value > prior
        self.worsened += value < prior


def reachable(
    data: Evidence, held_out: dict[str, set[Frame]], exclude: set[str]
) -> int:
    """Count targets for which any newly observed pair can be recombined."""
    return sum(
        any(
            (a, 1) in data.adjacent[i]
            and (b, -1) in data.adjacent[i]
            and (a, b) not in data.frames[i]
            for a, b in held_out.get(w, set())
        )
        for i, w in enumerate(data.words)
        if w not in exclude
    )


def report_sizes(
    words: list[str], groups: dict[str, list[list[int]]], exclude: set[str]
) -> None:
    """Report ties or sparse rows changing the number of available sources."""
    for name, group in groups.items():
        sizes = [len(s) for s, w in zip(group, words, strict=True) if w not in exclude]
        print(name, "supplier counts", dict(sorted(Counter(sizes).items())))


def evaluate(
    data: Evidence, groups: dict[str, list[list[int]]], show: list[str]
) -> None:
    """Score all targets outside both original evaluation lists."""
    exclude = {
        w
        for name in ["probes.txt", "replication.txt"]
        for _, line in probes(name)
        for w in line
    }
    controls = Matched(data.counts)
    dev, test = held("dev"), held("test")
    results: defaultdict[str, Result] = defaultdict(Result)
    trials = [generator(s) for s in range(1, 6)]
    n = 0
    for i, w in enumerate(data.words):
        if w in exclude:
            continue
        n += 1
        row = data.adjacent[i]
        occupied = data.frames[i]
        base = combinations_by_count(row, occupied)
        results["Target"].add(base, base, dev[w], test[w])
        results["Any witness"].add(
            combinations_by_count(row, occupied, data.witnessed), base, dev[w], test[w]
        )
        if w in show:
            print(
                "Target",
                w,
                "initial choices",
                sorted(base),
                "confirmed",
                sorted(base & test[w]),
            )
        for name, group in groups.items():
            sources = group[i]
            alternatives = [
                sources,
                *[controls.replace(i, sources, rng) for rng in trials],
            ]
            for trial, source_ids in enumerate(alternatives):
                pool = {f for j in source_ids for f in data.frames[j]}
                top = combinations_by_count(row, occupied, pool)
                key = name if not trial else f"{name} control {trial}"
                results[key].add(top, base, dev[w], test[w])
                if not trial and w in show:
                    print(
                        name,
                        [data.words[j] for j in sources],
                        sorted(top or base),
                        "confirmed",
                        sorted((top or base) & test[w]),
                    )
    print("Sources", len(data.words), "targets", n)
    print(
        "Possible in dev",
        reachable(data, dev, exclude),
        "test",
        reachable(data, test, exclude),
    )
    report_sizes(data.words, groups, exclude)
    print("Rule\tAvailable\tDev\tTest\tBetter\tWorse\tAlphabetic\tHits")
    for name, r in results.items():
        print(
            name,
            r.available,
            f"{float(r.dev):.2f}",
            f"{float(r.test):.2f}",
            r.improved,
            r.worsened,
            f"{float(r.alphabetic):.2f}",
            f"{float(r.lexical_hits):.2f}",
            sep="\t",
        )


def main() -> None:
    """Generate positions from unlabelled training sentences."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", nargs="+", type=str.casefold, default=[])
    args = parser.parse_args()
    data = read()
    adjacent, balanced_adjacent = nearest(data.adjacent, data.counts, K)
    frame, balanced_frame = nearest(data.frames, data.counts, K)
    evaluate(
        data,
        {
            "Adjacent": adjacent,
            "Adjacent-k": balanced_adjacent,
            "Frame": frame,
            "Frame-k": balanced_frame,
        },
        args.show,
    )


if __name__ == "__main__":
    main()
