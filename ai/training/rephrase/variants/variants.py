"""Look for a second exchange in words with similar beginnings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import DATA
from ai.training.rephrase.variants.collect import (
    DEST,
    FOLDS,
    FULL,
    evidence,
    fold,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.variants.collect import Counts

RULES = ("count", "coverage", "parallel", "bounded", "apart", "both")
ZERO = Fraction(0)
type Rank = tuple[Fraction, Fraction, int]
type Choices = dict[str, tuple[tuple[str, int], ...]]


def related(x: str, u: str) -> bool:
    """Allow a short change at one end with a substantial common beginning."""
    n = 0
    for a, b in zip(x, u, strict=False):
        if a != b:
            break
        n += 1
    return (
        n >= 3
        and len(x) != len(u)
        and 4 * n >= 3 * min(len(x), len(u))
        and max(len(x), len(u)) - n <= 4
    )


def aligned(x: str, y: str, u: str, v: str) -> bool:
    """Length must change the same way. Match the longer words' final letters."""
    if len(x) > len(u):
        return len(y) > len(v) and x[-1] == y[-1]
    return len(x) < len(u) and len(y) < len(v) and u[-1] == v[-1]


class Evidence(NamedTuple):
    """Two ways of counting positions shared by different utterances."""

    x: str
    y: str
    count: int
    coverage: Fraction
    apart: Fraction

    @classmethod
    def make(cls, x: str, y: str, row: Counts) -> Evidence:
        """Spend a shared frame for each row using both."""
        c, n, t = row
        return cls(x, y, c, Fraction(c, n - c), Fraction(max(c - t, 0), n - c))


class Offer(NamedTuple):
    """Direct evidence and all exchanges meeting the Mass requirements."""

    base: Evidence
    donors: tuple[Evidence, ...]

    def boost(self) -> Fraction:
        """Let one other pair, at most, contribute extra coverage."""
        return max((p.coverage for p in self.donors), default=ZERO)

    def scores(self) -> tuple[Rank, ...]:
        """Return scores in RULES order, breaking ties by coverage and count."""
        _, _, c, q, a = self.base
        extra = self.boost()
        other = max((p.apart for p in self.donors), default=ZERO)
        scores = (
            Fraction(c),
            q,
            q + extra,
            q + min(q, extra),
            a,
            a + min(a, other),
        )
        return tuple((s, q, c) for s in scores)


class Table:
    """Index all qualifying words by their first three letters."""

    def __init__(self, rows: Iterable[tuple[str, str, Counts]]) -> None:
        """Keep evidence in each direction."""
        self.values: dict[str, dict[str, Evidence]] = defaultdict(dict)
        for x, y, row in rows:
            self.values[x][y] = Evidence.make(x, y, row)
            self.values[y][x] = Evidence.make(y, x, row)
        by_start: dict[str, list[str]] = defaultdict(list)
        for x in sorted(self.values):
            by_start[x[:3]].append(x)
        self.relatives = {
            x: tuple(u for u in by_start[x[:3]] if related(x, u)) for x in self.values
        }

    def offers(self, x: str) -> list[Offer]:
        """Order competing words by spelling for the last tie."""
        out: list[Offer] = []
        for y, base in sorted(self.values.get(x, {}).items()):
            supports = tuple(
                self.values[u][v]
                for u in self.relatives[x]
                for v in self.relatives[y]
                if v in self.values[u] and aligned(x, y, u, v)
            )
            out.append(Offer(base, supports))
        return out


def rotations(options: list[Offer]) -> Counter[str]:
    """Pass each supplement to another choice of the same word in turn."""
    n = len(options)
    if n == 1:
        return Counter({options[0].base.y: 1})
    gains = [p.boost() for p in options]
    base = [p.base for p in options]
    result: Counter[str] = Counter()
    for offset in range(1, n):
        scores = [
            (p.coverage + gains[(i + offset) % n], p.coverage, p.count)
            for i, p in enumerate(base)
        ]
        result[base[scores.index(max(scores))].y] += 1
    return result


def best(options: list[Offer]) -> Iterator[tuple[str, Rank]]:
    """Choose one alternative per rule for an occurrence of this word."""
    for group in zip(*(option.scores() for option in options), strict=True):
        rank = max(group)
        yield options[group.index(rank)].base.y, rank


def write(held: int) -> None:
    """Freeze the winner for every word without accessing any sentence links."""
    table = Table(evidence(held))
    winners: dict[str, tuple[tuple[str, Rank], ...]] = {}
    shuffle: dict[str, Counter[str]] = {}
    stats: Counter[str] = Counter()
    strong: list[tuple[str, str]] = []
    for x in sorted(table.values):
        offers = table.offers(x)
        strong.extend(
            (x, p.base.y)
            for p in offers
            if x < p.base.y and min(p.base.coverage, p.boost()) >= Fraction(1, 8)
        )
        n = sum(bool(p.donors) for p in offers)
        stats["supported"] += n
        stats["covered"] += bool(n)
        stats["many"] += n >= 2
        winners[x] = tuple(best(offers))
        shuffle[x] = rotations(offers)
        for rule, (y, _) in zip(RULES, winners[x], strict=True):
            stats[rule] += y != winners[x][1][0]
    ranks = sorted({score for group in winners.values() for _, score in group})
    order = {s: i for i, s in enumerate(ranks, 1)}
    with (DEST / f"choices{held}.tsv").open("w", encoding="utf-8") as dest:
        for x, row in winners.items():
            results = [f"{y}/{order[score]}" for y, score in row]
            shifts = [f"{y}/{k}" for y, k in sorted(shuffle[x].items())]
            print(x, *results, ",".join(shifts), sep="\t", file=dest)
    print("Held", held, "words", len(winners), "directions", dict(stats), flush=True)
    print("Both coverages at least one eighth", strong, flush=True)


def decode(item: str) -> tuple[str, int]:
    """Unpack a word and one integer."""
    word, k = item.split("/")
    return word, int(k)


def load(held: int) -> tuple[Choices, dict[str, dict[str, int]]]:
    """Restore all frozen word decisions and rotation multiplicities."""
    rules: Choices = {}
    null: dict[str, dict[str, int]] = {}
    with (DEST / f"choices{held}.tsv").open(encoding="utf-8") as src:
        for line in src:
            x, *items, tail = line.split()
            rules[x] = tuple(map(decode, items))
            null[x] = dict(map(decode, tail.split(",")))
    return rules, null


def open_edits(line: str, rules: Choices) -> tuple[str, ...]:
    """Pick the highest ranked word at any position, then the earliest."""
    winners = ["-"] * len(RULES)
    scores = [0] * len(RULES)
    for at, x in enumerate(line.casefold().split()):
        for i, (word, rank) in enumerate(rules.get(x, ())):
            if rank > scores[i]:
                winners[i] = f"{at}/{word}"
                scores[i] = rank
    return tuple(winners)


def generate() -> None:
    """Write an open edit or an abstention for every held row in ID order."""
    for held in (FULL, *FOLDS):
        write(held)
    tables = {i: load(i)[0] for i in FOLDS}
    with (
        (DATA / "train.txt").open(encoding="utf-8") as rows,
        (DATA / "train.groups").open(encoding="utf-8") as groups,
        (DEST / "open.tsv").open("w", encoding="utf-8") as dest,
    ):
        for line, group in zip(rows, groups, strict=True):
            results = open_edits(line, tables[fold(group)])
            print(*results, sep="\t", file=dest)


def show(words: list[str]) -> None:
    """Print the winning alternatives, the direct evidence and its supplements."""
    table = Table(evidence(FULL))
    for x in words:
        choices = table.offers(x)
        print(x)
        for rule, (y, _) in zip(RULES, best(choices), strict=False):
            print(rule, y)
        for item in sorted(choices, key=lambda o: -o.base.coverage)[:8]:
            y = item.base
            print(
                f"{y.y} c={y.count} q={float(y.coverage):.5f} apart={float(y.apart):.5f}"
            )
            for p in sorted(item.donors, key=lambda o: -o.coverage):
                print(
                    f"  {p.x} / {p.y} q={float(p.coverage):.5f} apart={float(p.apart):.5f}"
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs="*")
    settings = parser.parse_args()
    if settings.words:
        show(settings.words)
    else:
        generate()
