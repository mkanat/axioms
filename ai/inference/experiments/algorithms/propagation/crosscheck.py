"""Differential checks using direct coordinates and no propagation in the oracle.

Run as a module from the repository root. The simple family is exhaustive
up to reversing alternatives, including the empty record. Nested and
four-Entity families sample deliberately overlapping participants. Every
candidate is checked in both orientations, reusing the index within a record.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded cases.
from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.geometry import Euclidean
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.propagation.local import consequences
from ai.inference.experiments.algorithms.propagation.propagate import propagate
from ai.inference.experiments.algorithms.propagation.relations import Relations
from ai.inference.experiments.algorithms.propagation.substitution import Substitution

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.experiments.algorithms.cases import Decision, Point, Query

type Record = tuple[list[Decision], list[Query]]


def _leaves(point: Point) -> set[int]:
    return {point} if isinstance(point, int) else _leaves(point[0]) | _leaves(point[1])


def _legal(query: Query) -> bool:
    # Each tree has depth at most two. Compare shares in units of 1/4.
    contributions = {
        tuple(_position(p, [4 * int(i == j) for i in range(4)]) for j in range(4))
        for p in query
    }
    return len(contributions) == 3 and any(
        len(set(items)) == 3 for items in product(*map(_leaves, query))
    )


def _pool(n: int, *, nested: bool) -> list[Point]:
    points: list[Point] = list(range(n))
    pairs = list(combinations(range(n), 2))
    points.extend(pairs)
    if nested:
        points.extend(product(range(n), pairs))
        points.extend(combinations(pairs, 2))
    return points


def simple() -> Iterator[Record]:
    """All legal queries against each possible single answer on three Entities."""
    points = _pool(3, nested=False)
    questions = [
        (p, x, y)
        for p in points
        for x, y in combinations(points, 2)
        if _legal((p, x, y))
    ]
    yield [], questions
    empty = Euclidean([])
    for query in questions:
        for answer in sorted(empty.answer(*query)):
            yield [(*query, answer)], questions


def _sample(rng: Random, points: list[Point]) -> Query:
    while True:
        p, x, y = rng.sample(points, 3)
        if _legal((p, x, y)):
            return p, x, y


def _position(p: Point, coords: list[int]) -> int:
    # Input coordinates are multiples of four and sampled trees have depth <= 2.
    if isinstance(p, int):
        return coords[p]
    a, b = (_position(i, coords) for i in p)
    if (a + b) % 2:
        raise ValueError("Nonintegral witness")
    return (a + b) // 2


def _sign(query: Query, coords: list[int]) -> int:
    p, x, y = (_position(i, coords) for i in query)
    left, right = abs(x - p), abs(y - p)
    return (left > right) - (left < right)


def nested() -> Iterator[Record]:
    """Mix strict and tied answers from small integer rulers with repeated leaves."""
    rng = Random(31009)
    points = _pool(3, nested=True)
    for _ in range(128):
        coords = rng.sample([0, 4, 8, 12, 16], 3)
        facts = []
        for _ in range(rng.randrange(1, 7)):
            query = _sample(rng, points)
            facts.append((*query, _sign(query, coords)))
        yield facts, [_sample(rng, points) for _ in range(8)]


def midpoint() -> Iterator[Record]:
    """Force a midpoint and ask four-Entity questions including disjoint orders.

    The first query tests distinctness lost by substituting the midpoint.
    The second and third become equivalent after substitution. The two
    encodings of the midpoint must agree about all remaining questions.
    """
    rng = Random(41009)
    points = _pool(4, nested=True)
    for _ in range(48):
        a, b, c, d = rng.sample(range(4), 4)
        middle = a, c
        queries: list[Query] = [
            (d, middle, (d, middle)),
            (d, b, a),
            (d, middle, a),
            ((a, b), (b, c), (a, d)),
            (d, (a, b), (c, b)),
            (c, (d, b), ((d, a), (d, c))),
            *(_sample(rng, points) for _ in range(3)),
        ]
        yield [(b, middle, (b, middle), 0)], queries
        yield [(a, b, middle, 0), (b, a, c, 0)], queries


def _midpoint_answer(facts: list[Decision], query: Query) -> frozenset[int]:
    """Solve four-Entity cases directly with B at the midpoint of A and C.

    Put A, B, C at 0, 1, 2 on a line and D at (u,v) anywhere but those
    three points. The difference of squared distances takes the form
    a*(u²+v²)+b*u+c. Values at u=-1,0,1 and v=0 give its coefficients
    up to positive scale. A positive discriminant gives a circle (or a
    line). At tangency, check whether its center is a forbidden point.
    """
    if len(facts) == 1:
        b, ends, _, _ = facts[0]
    else:
        _, b, ends, _ = facts[0]
    if not isinstance(b, int) or isinstance(ends, int):
        raise TypeError(facts)
    first, last = ends
    if not isinstance(first, int) or not isinstance(last, int):
        raise TypeError(facts)

    def value(u: int) -> int:
        ruler = [4 * u] * 4
        ruler[first], ruler[b], ruler[last] = 0, 4, 8
        p, x, y = (_position(t, ruler) for t in query)
        return (p - x) ** 2 - (p - y) ** 2

    negative, zero, positive = map(value, (-1, 0, 1))
    square = negative + positive - 2 * zero
    linear = positive - negative
    constant = 2 * zero
    if not square and not linear:
        return frozenset({(constant > 0) - (constant < 0)})
    disc = linear**2 - 4 * square * constant
    if disc > 0:
        return frozenset({-1, 0, 1})
    sign = 1 if square > 0 else -1
    if disc == 0 and -linear not in {0, 2 * square, 4 * square}:
        return frozenset({0, sign})
    return frozenset({sign})


def _inspect(facts: list[Decision], query: Query, expected: frozenset[int]) -> None:
    graph = Relations()
    for fact in facts:
        graph.decision(*fact)
    new = consequences(facts, graph)
    new.extend(propagate([*facts, *new], query, graph))
    if not expected <= graph.comparison(*query):
        raise AssertionError(("graph excludes possible answer", facts, query, expected))
    for p, x, y, v in new:
        if (p, x, y) == query and expected != {v}:
            raise AssertionError(("wrong deduction", facts, query, expected, v))
        if (p, y, x) == query and expected != {-v}:
            raise AssertionError(
                ("wrong reversed deduction", facts, query, expected, v)
            )
    substitution = Substitution(facts)
    if substitution.changed:
        p, x, y = (substitution.rewrite(i) for i in query)
        # Every original drawing also realizes the rewritten comparison.
        if substitution.safe and substitution.valid(p, x, y):
            transformed = Relations()
            for fact in substitution.facts:
                transformed.decision(*fact)
            if not expected <= transformed.comparison(p, x, y):
                raise AssertionError(
                    ("rewrite excludes possible answer", facts, query, expected)
                )


def _retry(facts: list[Decision], query: Query, expected: frozenset[int]) -> bool:
    """Try equivalent labelings on timeout. Never edit any timing measurements."""

    def rename(p: Point, labels: tuple[int, ...]) -> Point:
        if isinstance(p, int):
            return labels[p]
        return rename(p[0], labels), rename(p[1], labels)

    for labels in permutations(range(4)):
        if labels == (0, 1, 2, 3):
            continue
        model = Integrated(
            [
                (rename(p, labels), rename(x, labels), rename(y, labels), v)
                for p, x, y, v in facts
            ]
        )
        p, x, y = (rename(i, labels) for i in query)
        try:
            _compare(model, (p, x, y), expected)
        except TimeoutError:  # ruff: ignore[try-except-continue]  # Try the next labeling.
            continue
        return True
    return False


def _compare(model: Integrated, query: Query, expected: frozenset[int]) -> None:
    p, x, y = query
    actual = model.answer(p, x, y)
    if actual != expected:
        raise AssertionError((query, expected, actual))
    reverse = model.answer(p, y, x)
    if reverse != {-v for v in expected}:
        raise AssertionError((query, expected, reverse))


def check(records: Iterator[Record], *, fixed: bool = False) -> Counter[str]:
    """Compare complete answer sets. Any incomplete query is reported separately."""
    counts: Counter[str] = Counter()
    for facts, questions in records:
        counts["records"] += 1
        direct = Euclidean(facts, timeout_ms=500)
        model = Integrated(facts, timeout_ms=1000)
        for p, x, y in questions:
            try:
                expected = (
                    _midpoint_answer(facts, (p, x, y))
                    if fixed
                    else direct.answer(p, x, y)
                )
            except TimeoutError:
                counts["oracle_timeout"] += 1
                continue
            if not expected:
                raise AssertionError(("inconsistent", facts, p, x, y))
            _inspect(facts, (p, x, y), expected)
            try:
                _compare(model, (p, x, y), expected)
            except TimeoutError:
                counts["first_timeout"] += 1
                if not _retry(facts, (p, x, y), expected):
                    counts["unresolved"] += 1
                    continue
                counts["relabeled"] += 1
            counts[{1: "forced", 2: "partial", 3: "open"}[len(expected)]] += 1
    return counts


if __name__ == "__main__":
    for generate in (simple, nested, midpoint):
        print(
            generate.__name__,
            dict(check(generate(), fixed=generate is midpoint)),
            flush=True,
        )
