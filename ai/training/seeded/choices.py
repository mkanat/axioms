"""Hold a ranking fixed and vary only the supply of alternative spellings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.seeded.follow import columns, support, targets
from ai.training.seeded.run import load

if TYPE_CHECKING:
    from ai.training.seeded.follow import Rankings

SIZES = (2, 5, 20, 100, 500, 1000)


class Standing(NamedTuple):
    """Where the author's word falls among all permitted choices, including ties."""

    total: int
    lower: int
    equal: int
    supported: bool

    def offered(self, k: int) -> Fraction:
        """Credit for a compulsory choice among k words, including the actual one."""
        if not 1 <= k <= self.total:
            raise ValueError("Supply one to all of the available choices")
        ways = comb(self.lower + self.equal, k) - comb(self.lower, k)
        return Fraction(ways, self.equal * comb(self.total - 1, k - 1))

    def open_credit(self, k: int) -> Fraction:
        """Fill up to k places, abstaining where there is no positive evidence."""
        ahead = self.total - self.lower - self.equal
        if not self.supported or ahead >= k:
            return Fraction()
        return Fraction(min(self.equal, k - ahead), self.equal)


def standings(
    available: set[str], counts: Counter[str], scores: Rankings, actual: Counter[str]
) -> dict[str, Counter[Standing]]:
    """Compare with all eligible words and, separately, the true count band only."""
    if not actual.keys() <= available or not scores.keys() <= available:
        raise ValueError("Unexpected follower outside the eligible vocabulary")
    zero = Fraction()
    full: Counter[Fraction] = Counter()
    bands: dict[int, Counter[Fraction]] = defaultdict(Counter)
    for w in available:
        votes = scores.get(w, zero)
        full[votes] += 1
        bands[counts[w].bit_length()][votes] += 1
    results: dict[str, Counter[Standing]] = {"all": Counter(), "band": Counter()}
    for x, n in actual.items():
        value = scores.get(x, zero)
        band = bands[counts[x].bit_length()]
        for label, pool in (("all", full), ("band", band)):
            lower = sum(c for score, c in pool.items() if score < value)
            r = Standing(pool.total(), lower, pool[value], value > 0)
            results[label][r] += n
    return results


def report(method: str, label: str, ranks: Counter[Standing]) -> None:
    """Give the method the same set of questions at every number of choices."""
    total = ranks.total()
    minimum = min(r.total for r in ranks)
    print(method, label, total, "positions")
    print(
        "choices min/mean/max",
        minimum,
        f"{sum(r.total * n for r, n in ranks.items()) / total:.1f}",
        max(r.total for r in ranks),
        "no support",
        sum(n for r, n in ranks.items() if not r.supported),
    )
    for k in SIZES:
        if k <= minimum:
            credit = fsum(float(r.offered(k)) * n for r, n in ranks.items())
            print(k, f"{credit / total:.2%}")
    for k in (1, 5):
        points = sum((r.open_credit(k) * n for r, n in ranks.items()), Fraction())
        print("whole pool, first", k, "positions", points)


def run(corpus: str) -> None:
    """Repeat the two unpaired rankings in the open test, with unchanged eligibility."""
    train = load(corpus)
    prefixes = sorted(train.literal, key=lambda w: (-train.counts[w], w))[:256]
    gold = targets(train, corpus, "test", prefixes)
    print(
        sum(bool(row) for row in gold.values()),
        "prefixes with answers, best possible one spelling per prefix",
        sum(max(row.values(), default=0) for row in gold.values()),
    )
    cells = {w: list(columns(row)) for w, row in train.literal.items()}
    totals: dict[tuple[str, str], Counter[Standing]] = defaultdict(Counter)
    for p, row in gold.items():
        if not row:
            continue
        seen = train.after[p]
        available = cells.keys() - seen - {p}
        frequency = {w: Fraction(train.counts[w]) for w in available}
        for name, scores in (
            ("Mass", support(cells, seen, p)),
            ("Frequency", frequency),
        ):
            for label, ranks in standings(available, train.counts, scores, row).items():
                totals[(name, label)].update(ranks)
    for (method, label), ranks in totals.items():
        report(method, label, ranks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki"])
    run(parser.parse_args().corpus)
