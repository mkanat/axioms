"""Measure exact recovery, disagreements and assignment of orders to two sources."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import batched, combinations
from typing import TYPE_CHECKING

from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import RULES, answers
from ai.training.descriptions.order.write import STUDIES

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.order.prepare import Order
    from ai.training.descriptions.order.ranking import Answer

HEADER = (
    "group",
    "rule",
    "requests",
    "possible",
    "chance",
    "credit",
    "first",
    "ties",
    "joint_changed",
    "joint_gain",
    "joint_loss",
    "joint_first_gain",
    "joint_first_loss",
)
MATCHED = (
    "group",
    "rule",
    "bags",
    "identical_requests",
    "both_first",
    "one_first",
    "neither_first",
    "changed_winner_set",
    "prefer_observed",
    "prefer_swapped",
    "equal",
    "observed_minus_swapped",
)


class Summary:
    """Accumulate first-choice and shared credit on exactly the same questions."""

    def __init__(self) -> None:
        """Allocate a counter per rule."""
        self.n = 0
        self.possible = 0
        self.chance = 0.0
        self.credit = dict.fromkeys(RULES, 0.0)
        self.statistics: dict[str, Counter[str]] = {key: Counter() for key in RULES}

    def add(self, response: Answer) -> None:
        """Compare each answer, including ties, to the joint rule."""
        self.n += 1
        self.possible += response.total
        self.chance += 1 / (2 if response.pair else response.total)
        proposed = response.winners["joint"]
        first = proposed[0] == response.truth
        credit = response.credit("joint")
        for rule, ranks in response.winners.items():
            value = response.credit(rule)
            chosen = ranks[0] == response.truth
            self.credit[rule] += value
            row = self.statistics[rule]
            row["ties"] += len(ranks) > 1
            row["first"] += chosen
            row["joint_changed"] += ranks != proposed
            row["joint_gain"] += credit > value
            row["joint_loss"] += credit < value
            row["joint_first_gain"] += first and not chosen
            row["joint_first_loss"] += chosen and not first

    def rows(self, name: str) -> Iterator[tuple[str | int, ...]]:
        """Keep numerator totals for arbitrary checks on gains and losses."""
        for method in RULES:
            stats = self.statistics[method]
            yield (
                name,
                method,
                self.n,
                self.possible,
                f"{self.chance:.9f}",
                f"{self.credit[method]:.9f}",
                *(stats[k] for k in HEADER[6:]),
            )


def margin(a: Answer, b: Answer, key: str) -> Fraction:
    """Compute exact swap credit in the presence of different tie sizes."""

    def delta(x: Answer, y: Answer) -> Fraction:
        winners = x.winners[key]
        return Fraction(int(x.truth in winners) - int(y.truth in winners), len(winners))

    return delta(a, b) + delta(b, a)


class Pairs:
    """Test whether the two orders prefer the two paragraphs they came from."""

    def __init__(self) -> None:
        """Count all contrasts, including pairs in which neither order is written."""
        self.n = 0
        self.equal = 0
        self.margins: dict[str, Fraction] = dict.fromkeys(RULES, Fraction(0))
        self.statistics: dict[str, Counter[str]] = {key: Counter() for key in RULES}

    def add(self, a: Answer, b: Answer) -> None:
        """Compare the same possible strings under two different source positions."""
        if (
            a.bag != b.bag
            or a.target == b.target
            or a.pair != b.pair
            or a.seen != b.seen
            or a.ordinal >= b.ordinal
        ):
            raise ValueError("Contrast not matched")
        self.n += 1
        self.equal += a.points == b.points
        for rule in RULES:
            row = self.statistics[rule]
            first = sum(x.winners[rule][0] == x.truth for x in (a, b))
            row[("neither_first", "one_first", "both_first")[first]] += 1
            row["changed_winner_set"] += a.winners[rule] != b.winners[rule]
            gain = margin(a, b, rule)
            row["prefer_observed"] += gain > 0
            row["prefer_swapped"] += gain < 0
            row["equal"] += gain == 0
            self.margins[rule] += gain
            if (
                rule in {"short", "direct", "literal"} or a.points == b.points
            ) and a.winners[rule] != b.winners[rule]:
                raise ValueError("Writer changed without a change of input")

    def rows(self, name: str) -> Iterator[tuple[str | int, ...]]:
        """Keep the magnitude of the change as well as its sign."""
        for method in RULES:
            stats = self.statistics[method]
            yield (
                name,
                method,
                self.n,
                self.equal,
                *(stats[k] for k in MATCHED[4:-1]),
                f"{float(self.margins[method]):.9f}",
            )


def filters(x: Answer, *, distinct: bool) -> Iterator[str]:
    """Break down the primary comparison without filtering any writing requests."""
    yield "all"
    yield x.category()
    if distinct:
        yield "first_bag"
    if x.seen:
        yield "known"
        return
    yield f"new_{len(x.bag)}"
    yield "new_and" if "and" in x.bag else "new_other"
    if distinct:
        yield "new_first_bag"
    if all(word.isalpha() for word in x.bag):
        yield "new_alphabetic"
    if len(set(x.bag)) < len(x.bag):
        yield "new_repeated"
    if all(a for a, _ in x.points):
        yield "new_present"
    else:
        yield "new_missing"
    if not any(a for a, _ in x.points):
        yield "new_absent"
    if not any(b and b < c for a, b in x.points for c, d in x.points):
        yield "new_no_sign"
    else:
        yield "new_sign"


def ordinary(study: str, folder: Path) -> dict[str, Summary]:
    """Run all eligible rows using only open answers."""
    groups: dict[str, Summary] = defaultdict(Summary)
    seen: set[Order] = set()
    last = -1
    for x in answers(study, folder=folder):
        if x.ordinal <= last:
            raise ValueError("Open requests out of order")
        last = x.ordinal
        for name in filters(x, distinct=x.bag not in seen):
            groups[name].add(x)
        seen.add(x.bag)
    return groups


type Changes = tuple[tuple[str, str], ...]


def changes(a: Order, b: Order) -> Changes:
    """Align duplicate spellings in occurrence order, then count inversions."""
    if sorted(a) != sorted(b):
        raise ValueError("Different bags")
    remaining = list(enumerate(b))
    moves = []
    for word in a:
        match = next(i for i, (_, other) in enumerate(remaining) if word == other)
        moves.append(remaining.pop(match))
    return tuple(
        sorted(
            (min(x, y), max(x, y)) for (i, x), (j, y) in combinations(moves, 2) if i > j
        )
    )


def contrast_groups(a: Answer, b: Answer, visited: set[Changes]) -> Iterator[str]:
    """Separate repeated comparisons and opportunities to observe a source reversal."""
    yield ""
    yield "_known" if a.seen else "_new"
    yield "_both" if a.truth in a.seen and b.truth in b.seen else "_incomplete"
    yield "_and" if "and" in a.bag else "_other"
    signature = changes(a.target, b.target)
    if signature not in visited:
        yield "_first_change"
        visited.add(signature)

    def directions(record: Answer) -> Iterator[int]:
        positions = dict(zip(record.bag, record.points, strict=True))
        for x, y in signature:
            i, j = positions[x]
            k, m = positions[y]
            yield int(0 < j < k) - int(0 < m < i)

    reversed_source = any(
        i * j < 0 for i, j in zip(directions(a), directions(b), strict=True)
    )
    yield "_reversed" if reversed_source else "_unchanged"


def contrasts(
    study: str,
    folder: Path,
    groups: dict[str, Summary],
    matched: dict[str, Pairs],
    *,
    restricted: bool,
) -> None:
    """Give each same-bag contrast one vote per rule."""
    seen: set[Order] = set()
    visited: set[Changes] = set()
    name = "paired_two" if restricted else "paired_open"
    for a, b in batched(
        answers(study, paired=True, restricted=restricted, folder=folder), 2
    ):
        if a.bag in seen:
            raise ValueError("Repeated matched bag")
        seen.add(a.bag)
        for suffix in contrast_groups(a, b, visited):
            key = name + suffix
            groups[key].add(a)
            groups[key].add(b)
            matched[key].add(a, b)


def score(study: str, folder: Path = WORK) -> None:
    """Publish tabular counts with a single row per method and comparison group."""
    groups: dict[str, Summary] = (
        defaultdict(Summary) if study == "reserve" else ordinary(study, folder)
    )
    matched: dict[str, Pairs] = defaultdict(Pairs)
    for restricted in (False, True):
        contrasts(study, folder, groups, matched, restricted=restricted)

    with (folder / f"{study}.score.tsv").open("w", encoding="utf-8") as score_out:
        print(*HEADER, sep="\t", file=score_out)
        for key in sorted(groups):
            for row in groups[key].rows(key):
                print(*row, sep="\t", file=score_out)
                if row[1] in {"short", "joint", "source"} and key in {
                    "all",
                    "new",
                    "paired_open",
                    "paired_two",
                }:
                    print(*row)
    with (folder / f"{study}.paired.tsv").open("w", encoding="utf-8") as pairs_out:
        print(*MATCHED, sep="\t", file=pairs_out)
        for key in sorted(matched):
            for row in matched[key].rows(key):
                print(*row, sep="\t", file=pairs_out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    score(parser.parse_args().study)
