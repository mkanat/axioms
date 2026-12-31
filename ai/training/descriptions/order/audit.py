"""Independently reconstruct a sample of decisions using plain strings and counts."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, permutations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import Descriptions, Introductions
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import RULES, answers
from ai.training.descriptions.order.write import STUDIES, data, teaching

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.descriptions.order.prepare import Order
    from ai.training.descriptions.order.ranking import Answer

type Edge = tuple[int, int]
type Shape = tuple[bool, bool, int, bool]
type Pair = tuple[str, str]
type Marks = dict[Pair, int]
type Cells = Counter[Shape]
# Tabs cannot occur inside either word stream.
BEGIN = "\tBEGIN"
END = "\tEND"


def shape(a: Edge, b: Edge) -> Shape:
    """Compare both ends directly. Preserve presence even if no direction is known."""
    have_a = bool(a[1])
    have_b = bool(b[1])
    sign = 0
    touch = False
    if have_a and have_b:
        sign = int(max(a) < min(b)) - int(max(b) < min(a))
        touch = max(min(b) - max(a), min(a) - max(b)) == 1
    return have_a, have_b, sign, touch


def accept(rule: str, example: Shape, current: Shape) -> bool:
    """Decide whether this one earlier comparison participates in the majority."""
    if rule == "short":
        return True
    a, b, direction, touch = current
    if rule == "mirror":
        return example == (a, b, -direction, touch)
    if rule == "unsigned":
        return (
            example[:2] == (a, b)
            and example[3] == touch
            and abs(direction) == abs(example[2])
        )
    if rule == "sign":
        return example[:3] == current[:3]
    if rule == "present":
        return example[:2] == (a, b)
    if rule in {"joint", "early"}:
        return example == current
    raise ValueError("Unknown conditional rule")


def vote(rule: str, evidence: Cells, current: Shape) -> int:
    """Count eligible votes once for the requested majority, then consider fallback."""
    if rule == "source":
        return current[2]
    if rule in {"direct", "literal"}:
        return 0
    s = sum(
        value for example, value in evidence.items() if accept(rule, example, current)
    )
    if s == 0:
        s = evidence.total()
    return (s > 0) - (s < 0)


def pieces(row: Order, size: int) -> Iterator[Order]:
    """Include the row boundaries in all local evidence."""
    padded = (BEGIN, *row, END)
    for i in range(len(padded) - size + 1):
        yield padded[i : i + size]


class Observations:
    """Retain exact string counts for the requested sample only."""

    def __init__(self, items: Iterable[Answer]) -> None:
        """Collect needed keys independently of the order writer."""
        self.words: set[str] = set()
        self.whole: Counter[Order] = Counter()
        self.local: Counter[Order] = Counter()
        self.preferences: dict[Pair, Cells] = {}
        self.needed: set[Order] = set()
        self.bags = {x.bag for x in items}
        self.n = 0
        for bag in self.bags:
            self.words.update(bag)
            for a, b in combinations(sorted(set(bag)), 2):
                self.preferences[(a, b)] = Counter()
            for order in permutations(bag):
                self.needed.update(pieces(order, 2))
                self.needed.update(pieces(order, 3))

    def count(self, row: Order, fields: str) -> None:
        """Check every eligible pair by comparing all its positions."""
        pool = self.words.intersection(row)
        self.n += 1
        if not pool:
            return
        if len(pool) == len(set(row)) and tuple(sorted(row)) in self.bags:
            self.whole[row] += 1
        for size in (2, 3):
            for part in pieces(row, size):
                if part in self.needed:
                    self.local[part] += 1
        positions: dict[str, Edge] = {}
        for a, b in combinations(sorted(pool), 2):
            if (a, b) not in self.preferences:
                continue
            if not positions:
                values = iter(map(int, fields.split()))
                positions = dict(
                    zip(row, zip(values, values, strict=True), strict=True)
                )
            comparisons = {
                i < j
                for i, word in enumerate(row)
                if word == a
                for j, other in enumerate(row)
                if other == b
            }
            if len(comparisons) == 1:
                category = shape(positions[a], positions[b])
                self.preferences[(a, b)][category] += 1 if True in comparisons else -1

    def read(self, files: Iterable[Path]) -> None:
        """Read training rows with no numeric token mapping."""
        for path in files:
            with path.open(encoding="utf-8") as lines:
                for line in lines:
                    target, fields = line.split("\t")
                    self.count(tuple(target.split()), fields)

    def marks(self, x: Answer) -> dict[str, Marks]:
        """Turn training observations into a directional vote for each comparison."""
        points = dict(zip(x.bag, x.points, strict=True))
        result: dict[str, Marks] = {name: {} for name in RULES}
        for a, b in combinations(sorted(points), 2):
            profile = shape(points[a], points[b])
            for rule, marks in result.items():
                preference = vote(rule, self.preferences[(a, b)], profile)
                marks[(a, b)] = int(preference > 0)
                marks[(b, a)] = int(preference < 0)
        return result

    def scores(
        self, order: Order, marks: dict[str, Marks]
    ) -> Iterator[tuple[str, tuple[int, ...]]]:
        """Score all rules on one actual order."""
        triples = sorted(self.local[t] for t in pieces(order, 3))
        pairs = sorted(self.local[p] for p in pieces(order, 2))
        three = sum(k > 0 for k in triples)
        two = sum(k > 0 for k in pairs)
        complete = self.whole[order]
        comparisons = list(combinations(order, 2))
        for rule, votes in marks.items():
            agreed = sum(votes.get(pair, 0) for pair in comparisons)
            if rule == "early":
                top = (agreed, three, two, complete)
            elif rule == "literal":
                top = (complete, three, two, agreed)
            else:
                top = (three, two, agreed, complete)
            yield rule, (*top, *triples, *pairs)


class Result(NamedTuple):
    """Record the independent set of tied winners and of observed orders."""

    ranks: dict[str, list[int]]
    observed: list[int]
    total: int


def independent(x: Answer, memory: Observations) -> Result:
    """Use the Python permutation iterator with explicit duplicate removal."""
    orders = sorted(set(permutations(x.bag)))
    votes = memory.marks(x)
    observed = []
    keys: dict[str, tuple[int, ...]] = {}
    ranks: dict[str, list[int]] = {}
    for rank, order in enumerate(orders):
        if memory.whole[order]:
            observed.append(rank)
        if x.pair and rank not in x.pair:
            continue
        for name, score in memory.scores(order, votes):
            if score > keys.get(name, ()):
                keys[name] = score
                ranks[name] = []
            if score == keys[name]:
                ranks[name].append(rank)
    if orders[x.truth] != x.target:
        raise ValueError("Target had the wrong rank")
    return Result(ranks, observed, len(orders))


def check(x: Answer, memory: Observations) -> None:
    """Check every winning permutation for every rule, even if the target loses."""
    result = independent(x, memory)
    if list(x.seen) != result.observed or x.total != result.total:
        raise ValueError(f"Known orders or options differ on {x.ordinal}")
    for rule, ranks in x.winners.items():
        if list(ranks) != result.ranks[rule]:
            raise ValueError(f"Winners differ on {x.ordinal} for {rule}")


def original(x: Answer, first: str, short: str) -> None:
    """Derive all visible positions from the two case-folded source rows."""
    target = tuple(short.casefold().split())
    tokens = first.casefold().split()
    points = []
    for word in sorted(target):
        indices = [i for i, w in enumerate(tokens, 1) if w == word]
        points.append((min(indices, default=0), max(indices, default=0)))
    if tuple(points) != x.points or target != x.target or not tokens:
        raise ValueError(f"Incorrect projection on {x.ordinal}")


def sample(study: str) -> list[Answer]:
    """Check regular ordinals and the first 25 same-bag contrasts in both tasks."""
    result: list[Answer] = []
    if study != "reserve":
        result = [x for x in answers(study) if x.ordinal % 1009 == 0]
    for restricted in (False, True):
        for i, x in enumerate(answers(study, paired=True, restricted=restricted)):
            if i >= 50:
                break
            result.append(x)
    return result


def audit(study: str) -> None:
    """Reconstruct positions from source text, then every decision from teaching rows."""
    selected = sample(study)
    split = "train" if study == "reserve" else data(study)
    with Introductions(split) as first, Descriptions(split) as short:
        for x in selected:
            original(x, first.text(x.ordinal), short.text(x.ordinal))
    memory = Observations(selected)
    memory.read(teaching(study, WORK))
    for x in selected:
        check(x, memory)
    print(
        study,
        memory.n,
        "training rows",
        len(selected),
        "responses",
        sum(x.total if not x.pair else 2 for x in selected),
        "orders",
        len(RULES),
        "rules verified",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    audit(parser.parse_args().study)
